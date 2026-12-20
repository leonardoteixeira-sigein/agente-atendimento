"""Monitor: lê as filas do Movidesk sozinho (pela extensão) e executa as ações pendentes.

Uma thread em segundo plano:
- a cada 10 s executa as ações do Movidesk pendentes (macro, status, resposta);
- a cada `intervalo_min` (padrão 2 min), dentro do horário, lê as filas e encaminha o que chegou.
Tudo só acontece com a extensão do Chrome conectada.
"""
from __future__ import annotations

import os
import threading
import time
from datetime import datetime
from zoneinfo import ZoneInfo

from sqlalchemy import select
from sqlalchemy.orm import Session

from . import acoes_movidesk, ajustes, banco, coleta, movidesk, ponte, regras, tempo_real, trabalho
from .config import Config
from .modelos import AcaoMovidesk, Atendimento

FUSO = ZoneInfo("America/Sao_Paulo")
LIMITE = 50
MAX_PAGINAS = 10
INTERVALO_ACOES = 10

_estado = {"ultima_leitura": 0.0, "erro": "", "ativo": False, "lidos": 0}
_acordar = threading.Event()
_forcar = threading.Event()
_parar = threading.Event()
_thread: threading.Thread | None = None


def estado() -> dict:
    return dict(_estado)


def _ler_fila(md: acoes_movidesk.Movidesk, visao: str) -> list[dict]:
    itens = []
    for pagina in range(MAX_PAGINAS):
        j = md.fila(visao, pagina, LIMITE)
        itens += j.get("results") or j.get("data") or []
        if not j.get("hasMore"):
            break
    return itens


def _historico(db: Session, md: acoes_movidesk.Movidesk, ids: list[str], cfg: Config) -> dict[str, list]:
    """Busca o histórico dos tickets. Nada fica gravado sem commit enquanto espera a extensão (senão o SQLite
    fica travado para a tela e o agente local); tudo é gravado de uma vez no fim."""
    db.commit()
    atendentes = {cfg.meu_nome_movidesk} | {r for (r,) in db.execute(
        select(Atendimento.responsavel_externo).where(Atendimento.origem == "movidesk").distinct()) if r}
    alvos = [(aid, a.movidesk_id, a.chave_externa) for aid in dict.fromkeys(ids)
             if (a := db.get(Atendimento, aid)) is not None]
    db.commit()
    lidos: dict[str, list] = {}
    with db.no_autoflush:
        for aid, movidesk_id, numero in alvos:
            try:
                ticket_id = movidesk_id or md.pagina(numero)["id"]
                hist = movidesk.acoes_lista(md.dados(ticket_id), atendentes)
            except movidesk.SessaoExpirada:
                raise
            except Exception:  # noqa: BLE001  (sem histórico, fica a descrição)
                continue
            if hist:
                lidos[aid] = hist
    for aid, hist in lidos.items():
        db.get(Atendimento, aid).historico = hist
    db.commit()
    return lidos


def _cliente_por_ultimo(hist: list[dict]) -> bool:
    publicas = [h for h in hist or [] if h.get("tipo") != "interna"]
    return bool(publicas) and publicas[-1].get("tipo") == "cliente"


def ciclo_movidesk(db: Session, cfg: Config, md: acoes_movidesk.Movidesk, agora: datetime,
                   forcar: bool = False) -> dict:
    if not forcar and not movidesk.no_horario(agora, cfg.horario, cfg.dias):
        return {"lido": False, "motivo": "fora do horário"}
    try:
        por_fila = [(nome, _ler_fila(md, visao)) for visao, nome in cfg.filas]
        r = coleta.processar_movidesk(db, movidesk.juntar_filas(por_fila), cfg.meu_nome_movidesk)
        lidos = _historico(db, md, r["novos"] + r["atualizados"] + r["cliente_respondeu"]
                           + r["conferir_resposta"], cfg)
    except movidesk.SessaoExpirada as e:
        ponte.movidesk.sessao_expirada = True
        _estado["erro"] = f"Sessão do Movidesk expirada: entre no Movidesk de novo. ({e})"
        tempo_real.avisar("status", {})
        return {"lido": False, "motivo": "sessão do Movidesk expirada"}
    except (movidesk.FalhaMovidesk, ponte.PonteFalhou) as e:
        _estado["erro"] = str(e)
        return {"lido": False, "motivo": str(e)}
    ponte.movidesk.sessao_expirada = False
    _estado.update(ultima_leitura=time.time(), erro="", lidos=sum(len(i) for _, i in por_fila))
    for aid in r["conferir_resposta"]:
        a = db.get(Atendimento, aid)
        if a is not None and a.etapa == "aguardando_cliente" and _cliente_por_ultimo(lidos.get(aid)):
            a.etapa, a.cliente_respondeu = "novo", True
            r["cliente_respondeu"].append(aid)
    db.commit()
    if not r["primeira_leitura"]:
        for aid in r["novos"] + r["cliente_respondeu"]:
            a = db.get(Atendimento, aid)
            if a is not None:
                trabalho.despachar(db, a, cfg)
        regras.conferir_espelho(db, cfg)
    if r["novos"] or r["atualizados"] or r["cliente_respondeu"] or r["sairam"]:
        tempo_real.avisar("atendimentos", {"novos": len(r["novos"])})
    return {"lido": True, **r}


def executar_acoes(db: Session, md, cfg: Config) -> int:
    """Executa as pendentes em ordem. Com a sessão do Movidesk expirada, espera (não transforma tudo em erro)."""
    if ponte.movidesk.sessao_expirada:
        return 0
    n = 0
    for acao in db.scalars(select(AcaoMovidesk).where(AcaoMovidesk.estado == "pendente")
                           .order_by(AcaoMovidesk.id)).all():
        acoes_movidesk.executar(db, acao, md, cfg)
        n += 1
        tempo_real.avisar("atendimentos", {"id": acao.atendimento_id})
    return n


# ---------- thread ----------

def _laco() -> None:
    _estado["ativo"] = True
    proxima_leitura = 0.0
    md = acoes_movidesk.Movidesk(acoes_movidesk.transporte_pela_ponte(ponte.movidesk))
    while not _parar.is_set():
        try:
            if ponte.movidesk.conectada():
                with banco.SessionLocal() as db:
                    cfg = ajustes.efetiva(db)
                    executar_acoes(db, md, cfg)
                    forcar = _forcar.is_set()
                    if forcar or time.time() >= proxima_leitura:
                        _forcar.clear()
                        ciclo_movidesk(db, cfg, md, datetime.now(FUSO), forcar=forcar)
                        proxima_leitura = time.time() + cfg.intervalo_min * 60
        except Exception as e:  # noqa: BLE001  (o monitor nunca morre)
            _estado["erro"] = f"Erro no monitor: {e}"
        _acordar.wait(INTERVALO_ACOES)
        _acordar.clear()
    _estado["ativo"] = False


def iniciar_se_preciso() -> None:
    global _thread
    if os.environ.get("CENTRAL_SEM_MONITOR") or (_thread and _thread.is_alive()):
        return
    _parar.clear()
    _thread = threading.Thread(target=_laco, name="monitor", daemon=True)
    _thread.start()


def parar() -> None:
    _parar.set()
    _acordar.set()


def verificar_agora() -> None:
    _forcar.set()
    _acordar.set()


def acordar() -> None:
    _acordar.set()
