"""Transforma o que a extensão leu (Movidesk e BootComp) em atendimentos da Central."""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from . import triagem
from .modelos import AcaoMovidesk, Atendimento, agora
from .texto import normalizar

ABERTAS = ("novo", "trabalhando", "revisao", "aguardando_cliente")
STATUS_FINAIS = ("resolvido", "fechado", "cancelado")


def _encerrado(status: str) -> bool:
    s = normalizar(status)
    return any(f in s for f in STATUS_FINAIS)


def _novo_atendimento(origem: str, chave: str, dados: dict) -> Atendimento:
    a = Atendimento(origem=origem, chave_externa=chave, **dados)
    # o setor do BootComp ("Contábil") cobre todas as linhas: não entra na triagem
    categoria = a.categoria if origem == "movidesk" else ""
    a.linha = triagem.linha_de(a.titulo, categoria, a.descricao, a.fila)
    a.dificuldade = triagem.dificuldade(a.titulo, a.categoria, a.descricao)
    a.etapa = "novo"
    return a


def _resposta_em_aberto(db: Session, a: Atendimento) -> bool:
    """A resposta da Central ainda não terminou no Movidesk (pendente ou com falha)."""
    return db.scalar(select(AcaoMovidesk.id).where(
        AcaoMovidesk.atendimento_id == a.id, AcaoMovidesk.tipo == "responder",
        AcaoMovidesk.estado.in_(("pendente", "erro")))) is not None


def processar_movidesk(db: Session, tickets: list[dict], meu_nome: str) -> dict:
    """Cria/atualiza atendimentos a partir dos tickets das filas. Regras na spec, seção 6.5.

    "Cliente respondeu": o status saiu de "Aguardando cliente", ou a data da última ação mudou e o histórico mostra
    o cliente por último (decidido em monitor, com o histórico; aqui o ticket vai em `conferir_resposta`)."""
    existentes = {a.chave_externa: a for a in db.scalars(select(Atendimento).where(Atendimento.origem == "movidesk"))}
    primeira = not existentes
    novos, atualizados, respondeu, sairam, conferir = [], [], [], [], []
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
        if a.saiu_da_fila or a.ausencias:
            a.saiu_da_fila, a.ausencias = False, 0
            if a.etapa == "concluido" and a.etapa_anterior and not _encerrado(t["status"]):
                a.etapa, a.concluido_em = a.etapa_anterior, None
            a.etapa_anterior = ""
        mudou = (a.ultima_acao_data != t["ultima_acao_data"] or a.status_externo != t["status"]
                 or a.fila != t["fila"])
        if a.etapa == "aguardando_cliente" and not _encerrado(t["status"]) and not _resposta_em_aberto(db, a):
            if normalizar(t["status"]) != normalizar("Aguardando cliente"):
                a.etapa, a.cliente_respondeu = "novo", True
                respondeu.append(a.id)
            elif a.ultima_acao_data != t["ultima_acao_data"]:
                conferir.append(a.id)
        for k, v in campos.items():
            setattr(a, k, v)
        if mudou and a.id not in respondeu:
            atualizados.append(a.id)
    leitura_vazia_suspeita = not tickets and any(
        a.etapa in ABERTAS and not a.removido for a in existentes.values())
    if not leitura_vazia_suspeita:
        for n, a in existentes.items():
            if n in vistos or a.removido or a.etapa not in ABERTAS:
                continue
            a.ausencias += 1
            a.saiu_da_fila = True
            sairam.append(a.id)
            if a.ausencias >= 2:
                a.etapa_anterior, a.etapa, a.concluido_em = a.etapa, "concluido", agora()
    db.commit()
    return {"novos": novos, "atualizados": atualizados, "cliente_respondeu": respondeu, "sairam": sairam,
            "conferir_resposta": conferir, "primeira_leitura": primeira}


# ---------- BootComp ----------

def _historico_chat(mensagens: list[dict]) -> list[dict]:
    saida = []
    for m in mensagens[-300:]:
        texto = str(m.get("texto") or "").strip()
        if not texto and m.get("tipo") and m.get("tipo") != "text":
            texto = f"[{m.get('tipo')}]"
        de_mim = bool(m.get("de_mim"))
        saida.append({"id": str(m.get("id") or "")[:64], "data": str(m.get("data") or "")[:40],
                      "autor": str(m.get("autor") or ("Atendente" if de_mim else "Cliente"))[:120],
                      "tipo": "atendente" if de_mim else "cliente", "texto": texto[:6000]})
    return saida


def processar_bootcomp(db: Session, dados: dict) -> dict:
    """Recebe a leitura do BootComp (formato do script antigo v1.4). Encerra só com certeza (fechado ou de outro)."""
    if dados.get("erro"):
        return {"novos": [], "atualizados": [], "cliente_respondeu": [], "encerrados": 0, "acompanhar": [],
                "erro": str(dados["erro"])[:300]}
    novos, atualizados, respondeu, encerrados = [], [], [], 0
    for c in [c for c in (dados.get("conversas") or []) if c.get("id")]:
        cid = str(c["id"])[:64]
        contato = str(c.get("contato") or "Contato sem nome")[:120]
        hist = _historico_chat(c.get("mensagens") or [])
        a = db.scalar(select(Atendimento).where(Atendimento.origem == "bootcomp", Atendimento.chave_externa == cid))
        if a is None:
            primeira = next((h["texto"] for h in hist if h["tipo"] == "cliente" and h["texto"]), "")
            a = _novo_atendimento("bootcomp", cid, {
                "titulo": f"Chat · {contato}"[:200], "descricao": (primeira or "Atendimento pelo chat.")[:4000],
                "solicitante": contato, "entidade": str(c.get("empresa") or "")[:200],
                "categoria": str(c.get("setor") or "")[:100], "fila": "BootComp", "filas": ["BootComp"],
                "status_externo": str(c.get("status") or "")[:60], "historico": hist})
            db.add(a)
            db.flush()
            novos.append(a.id)
            continue
        if a.removido:
            continue
        antes = a.historico or []
        if hist and (len(hist) != len(antes) or hist[-1]["id"] != (antes[-1]["id"] if antes else None)):
            novas = hist[len(antes):] if len(hist) > len(antes) else hist[-1:]
            a.historico = hist
            atualizados.append(a.id)
            if novas and novas[-1]["tipo"] == "cliente" and a.etapa in ("aguardando_cliente", "concluido"):
                a.etapa, a.cliente_respondeu, a.concluido_em = "novo", True, None
                respondeu.append(a.id)
        a.status_externo = str(c.get("status") or a.status_externo)[:60]
        a.saiu_da_fila = False
    abertas = {str(i) for i in (dados.get("abertas") or [])}
    eu = str(dados.get("eu") or "")
    situacao = {str(x.get("id")): x for x in (dados.get("situacao") or []) if x.get("id")}
    for a in db.scalars(select(Atendimento).where(Atendimento.origem == "bootcomp",
                                                  Atendimento.etapa != "concluido")).all():
        s = situacao.get(a.chave_externa)
        if not s or a.chave_externa in abertas or a.removido:
            continue
        fechado = bool(s.get("closed_at")) or normalizar(str(s.get("status") or "")) in (
            "closed", "finished", "resolved", "encerrado", "finalizado")
        dono = str(s.get("assigned_agent_id") or "")
        if fechado or (eu and dono and dono != eu):
            a.etapa, a.concluido_em, a.saiu_da_fila = "concluido", agora(), True
            encerrados += 1
    db.commit()
    acompanhar = [a.chave_externa for a in db.scalars(select(Atendimento).where(
        Atendimento.origem == "bootcomp", Atendimento.etapa != "concluido", Atendimento.removido.is_(False)))]
    return {"novos": novos, "atualizados": atualizados, "cliente_respondeu": respondeu, "encerrados": encerrados,
            "acompanhar": acompanhar[:150]}
