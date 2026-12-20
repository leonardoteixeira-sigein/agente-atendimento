"""Configuração efetiva = .env + o que a tela de Configurações gravou (tabela ajustes, chave 'config')."""
from __future__ import annotations

import dataclasses

from sqlalchemy.orm import Session

from . import config
from .config import Config, _filas
from .modelos import Ajuste

EDITAVEIS = ("intervalo_min", "horario", "dias", "acoes_automaticas", "filas", "meu_nome_movidesk", "ext_id")


def gravados(db: Session) -> dict:
    a = db.get(Ajuste, "config")
    return dict(a.valor) if a and isinstance(a.valor, dict) else {}


def efetiva(db: Session) -> Config:
    cfg = dataclasses.replace(config.carregar())
    g = gravados(db)
    for k, v in g.items():
        if k == "filas" and isinstance(v, str):
            filas = _filas(v)
            if filas:
                cfg.filas = filas
        elif k in ("intervalo_min",) and v:
            cfg.intervalo_min = max(1, int(v))
        elif k in ("horario", "dias", "meu_nome_movidesk") and v:
            setattr(cfg, k, str(v))
        elif k == "acoes_automaticas":
            cfg.acoes_automaticas = bool(v)
    return cfg


def gravar(db: Session, dados: dict) -> dict:
    atual = gravados(db)
    for k, v in dados.items():
        if k in EDITAVEIS:
            atual[k] = v
    a = db.get(Ajuste, "config")
    if a:
        a.valor = atual
    else:
        db.add(Ajuste(chave="config", valor=atual))
    db.commit()
    return atual


def para_tela(db: Session) -> dict:
    cfg = efetiva(db)
    return {"intervalo_min": cfg.intervalo_min, "horario": cfg.horario, "dias": cfg.dias,
            "acoes_automaticas": cfg.acoes_automaticas, "meu_nome_movidesk": cfg.meu_nome_movidesk,
            "filas": ",".join(f"{v}:{n}" for v, n in cfg.filas), "ext_id": gravados(db).get("ext_id", ""),
            "chave": config.chave(), "movidesk_url": cfg.movidesk_url, "modelo": cfg.claude_modelo}
