"""Casos resolvidos: o que o atendente enviou vira caso; a confiança sobe com aprovação e cai com correção."""
from __future__ import annotations

import difflib
import math
import re
from collections import Counter

from sqlalchemy import select
from sqlalchemy.orm import Session

from . import lgpd
from .modelos import Atendimento, Caso
from .texto import tokens

LIMIAR_ALTA = 0.42
LIMIAR_MEDIA = 0.22
CONFIANCA_ALTA = 0.6
CONFIANCA_INICIAL = 0.5
SEM_MUDANCA = 0.9

_SAUDACAO = re.compile(r"^\s*(ol[aá]|oi|prezad[oa]s?|bom dia|boa tarde|boa noite|caro|cara|sr\.?|sra\.?)\b.*$",
                       re.I | re.M)
_DESPEDIDA = re.compile(r"^\s*(atenciosamente|att\.?|abra[cç]os?|cordialmente|fico [aà] disposi|qualquer d[uú]vida|"
                        r"estamos [aà] disposi|permane[cç]o [aà] disposi|obrigad[oa])\b", re.I | re.M)


def primeira_do_cliente(a: Atendimento) -> str:
    for h in a.historico or []:
        if h.get("tipo") == "cliente" and (h.get("texto") or "").strip():
            return h["texto"]
    return a.descricao or ""


def texto_do_problema(a: Atendimento) -> str:
    return f"{a.titulo}\n{primeira_do_cliente(a)}"


def _limpar_resposta(texto: str) -> str:
    corpo = texto or ""
    m = _DESPEDIDA.search(corpo)
    if m:
        corpo = corpo[:m.start()]
    corpo = _SAUDACAO.sub("", corpo)
    return re.sub(r"\n{3,}", "\n\n", corpo).strip()


def buscar_casos(db: Session, texto: str, linha: str, n: int = 3) -> list[dict]:
    consulta = set(tokens(texto))
    if not consulta:
        return []
    candidatos = db.scalars(select(Caso).where(Caso.ativo.is_(True), Caso.linha == linha)).all()
    if not candidatos:
        return []
    docs = [set(tokens(c.problema + " " + c.solucao)) for c in candidatos]
    df = Counter(p for d in docs for p in d)
    total = len(docs)

    def idf(p: str) -> float:
        return math.log(1 + (total - df[p] + 0.5) / (df[p] + 0.5))

    peso_consulta = sum(idf(p) for p in consulta) or 1.0
    achados = []
    for c, d in zip(candidatos, docs):
        sim = sum(idf(p) for p in consulta & d) / peso_consulta
        if sim < LIMIAR_MEDIA:
            continue
        nivel = "alta" if sim >= LIMIAR_ALTA and c.confianca >= CONFIANCA_ALTA else "media"
        achados.append({"id": c.id, "problema": c.problema, "solucao": c.solucao, "confianca": round(c.confianca, 2),
                        "similaridade": round(sim, 3), "nivel": nivel})
    achados.sort(key=lambda x: (x["nivel"] != "alta", -x["similaridade"] * x["confianca"]))
    return achados[:n]


def aprender(db: Session, a: Atendimento, texto_enviado: str, nomes: list[str]) -> Caso:
    """Registra o que foi enviado. Sem mudança sobre o caso usado: aprova o caso. Com mudança: caso novo."""
    usado = db.get(Caso, a.caso_usado_id) if a.caso_usado_id else None
    mudou = True
    if a.rascunho:
        mudou = difflib.SequenceMatcher(None, a.rascunho.strip(), texto_enviado.strip()).ratio() < SEM_MUDANCA
    if usado and not mudou:
        usado.aprovacoes += 1
        usado.usos += 1
        usado.confianca = min(1.0, usado.confianca + 0.1)
        db.commit()
        return usado
    if usado:
        usado.correcoes += 1
        usado.usos += 1
        usado.confianca = max(0.1, usado.confianca - 0.15)
    todos_nomes = [n for n in [a.solicitante, *nomes, *(h.get("autor", "") for h in a.historico or [])] if n]
    caso = Caso(
        linha=a.linha if a.linha != "sem_linha" else "contabil",
        problema=lgpd.anonimizar(texto_do_problema(a), todos_nomes)[:1500],
        solucao=lgpd.anonimizar(_limpar_resposta(texto_enviado), todos_nomes)[:4000],
        origem="correcao" if (a.rascunho and mudou) else "enviado",
        confianca=CONFIANCA_INICIAL,
        atendimento_ref=f"{a.origem}:{a.chave_externa}",
    )
    db.add(caso)
    db.commit()
    return caso


def rascunho_do_caso(caso: Caso, a: Atendimento | None) -> str:
    return f"Olá!\n\n{caso.solucao.strip()}\n\nQualquer dúvida, estamos à disposição."
