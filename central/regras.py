"""Regras do Movidesk: o que a Central faz sozinha quando o agente pega um ticket, e o espelho de status.

Decisão do Leonardo (spec 9): como no projeto antigo. Proteções: nada de ticket de outro atendente, uma macro por
ticket, status só corrigido quando está em "Na fila", "Em atendimento" ou "Novo", interruptor em Configurações.
"""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from .config import Config
from .modelos import AcaoMovidesk, Atendimento
from .texto import normalizar

CONTROLADOS = ("na fila", "em atendimento", "novo")


def _meu(a: Atendimento, cfg: Config) -> bool:
    return not a.responsavel_externo or normalizar(a.responsavel_externo) == normalizar(cfg.meu_nome_movidesk)


def _pendente(db: Session, a: Atendimento, tipo: str, estados=("pendente",)) -> bool:
    return db.scalar(select(AcaoMovidesk.id).where(AcaoMovidesk.atendimento_id == a.id, AcaoMovidesk.tipo == tipo,
                                                   AcaoMovidesk.estado.in_(estados))) is not None


def _enfileirar(db: Session, a: Atendimento, tipo: str, **parametros) -> AcaoMovidesk:
    acao = AcaoMovidesk(atendimento_id=a.id, tipo=tipo, parametros=parametros)
    db.add(acao)
    db.commit()
    return acao


def _fila_do_time(a: Atendimento, cfg: Config) -> bool:
    return bool(cfg.filas) and normalizar(a.fila) == normalizar(cfg.filas[0][1])


def _teste(a: Atendimento) -> bool:
    return (a.chave_externa or "").startswith("teste-")


def ao_assumir(db: Session, a: Atendimento, cfg: Config) -> list[AcaoMovidesk]:
    """Chamado quando o atendimento ganha agente (base ou Claude)."""
    if a.origem != "movidesk" or _teste(a) or not cfg.acoes_automaticas or not _meu(a, cfg):
        return []
    # uma macro por ticket: com macro pendente ou com falha, nada automático (a nova tentativa é manual)
    if _pendente(db, a, "macro_iniciar", ("pendente", "erro")):
        return []
    if _fila_do_time(a, cfg) and not a.macro_aplicada:
        a.assumido = True
        return [_enfileirar(db, a, "macro_iniciar")]
    a.assumido = True
    db.commit()
    if normalizar(a.status_externo) in ("na fila", "novo") and not _pendente(db, a, "status"):
        return [_enfileirar(db, a, "status", status="atendimento")]
    return []


def ao_enviar(db: Session, a: Atendimento, texto: str) -> AcaoMovidesk:
    """O clique "Enviar ao cliente": sempre enfileira, independente das ações automáticas."""
    return _enfileirar(db, a, "responder", texto=texto)


def status_desejado(a: Atendimento) -> str | None:
    """Só puxa para "Em atendimento" o que o agente está trabalhando; nunca devolve para "Na fila" sozinho."""
    if a.etapa in ("trabalhando", "revisao"):
        return "atendimento"
    return None


def conferir_espelho(db: Session, cfg: Config) -> list[AcaoMovidesk]:
    """Corrige o status no Movidesk quando ficou diferente da etapa (só em tickets já assumidos pela Central)."""
    if not cfg.acoes_automaticas:
        return []
    saida = []
    abertos = db.scalars(select(Atendimento).where(
        Atendimento.origem == "movidesk", Atendimento.removido.is_(False),
        Atendimento.etapa.in_(("novo", "trabalhando", "revisao")))).all()
    for a in abertos:
        if not a.assumido or _teste(a) or not _meu(a, cfg) or (_fila_do_time(a, cfg) and not a.macro_aplicada):
            continue
        atual = normalizar(a.status_externo)
        desejado = status_desejado(a)
        if not desejado or atual not in CONTROLADOS or atual == normalizar(cfg.status_nomes[desejado]):
            continue
        if _pendente(db, a, "status"):
            continue
        saida.append(_enfileirar(db, a, "status", status=desejado))
    return saida
