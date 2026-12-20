"""Transforma o que a extensão leu (Movidesk e BootComp) em atendimentos da Central."""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from . import triagem
from .modelos import Atendimento, agora
from .texto import normalizar

ABERTAS = ("novo", "trabalhando", "revisao", "aguardando_cliente")
STATUS_FINAIS = ("resolvido", "fechado", "cancelado")


def _encerrado(status: str) -> bool:
    s = normalizar(status)
    return any(f in s for f in STATUS_FINAIS)


def _novo_atendimento(origem: str, chave: str, dados: dict) -> Atendimento:
    a = Atendimento(origem=origem, chave_externa=chave, **dados)
    a.linha = triagem.linha_de(a.titulo, a.categoria, a.descricao, a.fila)
    a.dificuldade = triagem.dificuldade(a.titulo, a.categoria, a.descricao)
    a.etapa = "novo"
    return a


def processar_movidesk(db: Session, tickets: list[dict], meu_nome: str) -> dict:
    """Cria/atualiza atendimentos a partir dos tickets das filas. Regras na spec, seção 6.5."""
    existentes = {a.chave_externa: a for a in db.scalars(select(Atendimento).where(Atendimento.origem == "movidesk"))}
    primeira = not existentes
    novos, atualizados, respondeu, sairam = [], [], [], []
    vistos = set()
    for t in tickets:
        n = t["numero"]
        vistos.add(n)
        a = existentes.get(n)
        campos = {"movidesk_id": t["movidesk_id"], "titulo": t["titulo"][:200], "descricao": t["descricao"],
                  "solicitante": t["solicitante"], "entidade": t.get("entidade", ""), "categoria": t["categoria"],
                  "fila": t["fila"], "filas": list(t["filas"]), "urgencia": t["urgencia"], "prazo": t["prazo"],
                  "status_externo": t["status"], "responsavel_externo": t["responsavel"],
                  "ultima_acao_data": t["ultima_acao_data"]}
        if a is None:
            a = _novo_atendimento("movidesk", n, campos)
            db.add(a)
            db.flush()
            novos.append(a.id)
            continue
        if a.removido:
            continue
        mudou = (a.ultima_acao_data != t["ultima_acao_data"] or a.status_externo != t["status"]
                 or a.fila != t["fila"])
        if a.etapa == "aguardando_cliente" and not _encerrado(t["status"]) and (
                a.ultima_acao_data != t["ultima_acao_data"]
                or normalizar(t["status"]) != normalizar("Aguardando cliente")):
            a.etapa, a.cliente_respondeu = "novo", True
            respondeu.append(a.id)
        if a.saiu_da_fila or a.ausencias:
            a.saiu_da_fila, a.ausencias = False, 0
            if a.etapa == "concluido" and not _encerrado(t["status"]):
                a.etapa, a.concluido_em = "novo", None
        for k, v in campos.items():
            setattr(a, k, v)
        if mudou and a.id not in respondeu:
            atualizados.append(a.id)
    for n, a in existentes.items():
        if n in vistos or a.removido or a.etapa not in ABERTAS:
            continue
        a.ausencias += 1
        a.saiu_da_fila = True
        sairam.append(a.id)
        if a.etapa == "aguardando_cliente" or a.ausencias >= 2:
            a.etapa, a.concluido_em = "concluido", agora()
    db.commit()
    return {"novos": novos, "atualizados": atualizados, "cliente_respondeu": respondeu, "sairam": sairam,
            "primeira_leitura": primeira}
