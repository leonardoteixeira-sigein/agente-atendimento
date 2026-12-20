"""Agentes por linha: perfis em agentes/<linha>.md, regras comuns em agentes/_regras.md e o contrato JSON único
em agentes/contrato.schema.json (spec 7.3a: todo agente responde em JSON)."""
from __future__ import annotations

import json
from datetime import timedelta
from functools import lru_cache
from pathlib import Path

from jsonschema import Draft202012Validator
from sqlalchemy import select
from sqlalchemy.orm import Session

from .config import RAIZ
from .modelos import Atendimento, Caso

PASTA = RAIZ / "agentes"
LINHAS = ("contabil", "tesouraria", "planejamento", "prestacao")


@lru_cache(maxsize=None)
def _regras() -> str:
    return (PASTA / "_regras.md").read_text(encoding="utf-8").strip()


@lru_cache(maxsize=None)
def perfil(linha: str) -> dict:
    """{linha, nome, habilidades, instrucoes}; as instruções terminam sempre com as regras comuns."""
    arq = PASTA / f"{linha if linha in LINHAS else 'contabil'}.md"
    nome, habilidades, corpo = "", [], []
    for l in arq.read_text(encoding="utf-8").splitlines():
        if l.startswith("# ") and not nome:
            nome = l[2:].strip()
        elif l.lower().startswith("habilidades:") and not habilidades:
            habilidades = [h.strip() for h in l.split(":", 1)[1].split(",") if h.strip()]
        else:
            corpo.append(l)
    instrucoes = "\n".join(corpo).strip() + "\n\n" + _regras()
    return {"linha": linha, "nome": nome, "habilidades": habilidades, "instrucoes": instrucoes}


@lru_cache(maxsize=None)
def _contratos() -> dict:
    return json.loads((PASTA / "contrato.schema.json").read_text(encoding="utf-8"))


def contrato(tipo: str) -> dict:
    c = _contratos()[tipo]
    if "$ref_tipo" in c:
        c = _contratos()[c["$ref_tipo"]]
    return c


def validar(tipo: str, resultado) -> list[str]:
    erros = Draft202012Validator(contrato(tipo)).iter_errors(resultado)
    return [f"{'/'.join(str(p) for p in e.absolute_path) or 'resultado'}: {e.message}" for e in erros]


def metricas(db: Session) -> dict:
    saida = {}
    for linha in LINHAS:
        feitos = db.scalars(select(Atendimento).where(Atendimento.linha == linha,
                                                      Atendimento.texto_enviado != "")).all()
        sem_correcao = sum(1 for a in feitos if a.rascunho and a.rascunho.strip() == a.texto_enviado.strip())
        tempos = [(a.rascunho_em - a.criado_em) for a in feitos if a.rascunho_em and a.criado_em]
        minutos = (sum(tempos, timedelta()) / len(tempos)).total_seconds() / 60 if tempos else None
        casos = db.scalar(select(Caso.id).where(Caso.linha == linha).order_by(Caso.id.desc()).limit(1))
        saida[linha] = {"resolvidos": len(feitos),
                        "sem_correcao_pct": round(100 * sem_correcao / len(feitos)) if feitos else None,
                        "minutos_ate_rascunho": round(minutos, 1) if minutos is not None else None,
                        "tem_casos": casos is not None}
    return saida


@lru_cache(maxsize=None)
def perfil_artefatos() -> dict:
    """O agente de artefatos roda na pasta do artefatos-betha (com o CLAUDE.md dele); a Central acrescenta só como
    trabalhar por ela: navegador da Central, parar para perguntar e devolver o JSON do contrato."""
    return {"linha": "artefatos", "nome": "Agente de artefatos",
            "instrucoes": (PASTA / "artefatos_central.md").read_text(encoding="utf-8").strip()}
