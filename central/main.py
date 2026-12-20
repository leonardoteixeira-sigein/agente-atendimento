"""Servidor da Central de Atendimentos."""
from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI

from . import banco, config

VERSAO = "0.1"


@asynccontextmanager
async def ciclo_de_vida(app: FastAPI):
    if banco.engine is None:
        banco.usar_banco()
    banco.criar_tabelas()
    config.chave()
    yield


app = FastAPI(title="Central de Atendimentos", version=VERSAO, lifespan=ciclo_de_vida)


@app.get("/api/status")
def status() -> dict:
    return {"versao": VERSAO, "movidesk": {}, "bootcomp": {}, "motor": {}}
