"""Servidor da Central de Atendimentos."""
from __future__ import annotations

import hmac
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Header, HTTPException, WebSocket
from sqlalchemy.orm import Session

from . import banco, config, ponte, tempo_real, trabalho

VERSAO = "0.1"


@asynccontextmanager
async def ciclo_de_vida(app: FastAPI):
    if banco.engine is None:
        banco.usar_banco()
    banco.criar_tabelas()
    config.chave()
    yield


app = FastAPI(title="Central de Atendimentos", version=VERSAO, lifespan=ciclo_de_vida)


def sessao():
    s = banco.SessionLocal()
    try:
        yield s
    finally:
        s.close()


def exigir_chave(authorization: str = Header(default="")) -> None:
    recebida = authorization.removeprefix("Bearer ").strip()
    if not recebida or not hmac.compare_digest(recebida, config.chave()):
        raise HTTPException(401, "Chave da Central ausente ou errada.")


@app.get("/api/status")
def status(db: Session = Depends(sessao)) -> dict:
    return {"versao": VERSAO, "movidesk": ponte.movidesk.estado(), "bootcomp": dict(ponte.bootcomp_estado),
            "motor": trabalho.estado_motor(db)}


# ---------- agente local ----------

@app.get("/api/agente/trabalho", dependencies=[Depends(exigir_chave)])
def agente_trabalho(db: Session = Depends(sessao)) -> dict:
    return {"pacote": trabalho.pegar(db)}


@app.post("/api/agente/resultado", dependencies=[Depends(exigir_chave)])
def agente_resultado(dados: dict, db: Session = Depends(sessao)) -> dict:
    try:
        trabalho.receber_resultado(db, dados)
    except trabalho.ResultadoInvalido as e:
        raise HTTPException(422, str(e)) from e
    return {"ok": True}


@app.post("/api/agente/andamento", dependencies=[Depends(exigir_chave)])
def agente_andamento(dados: dict, db: Session = Depends(sessao)) -> dict:
    trabalho.andamento(db, str(dados.get("pacote_id") or ""), str(dados.get("passo") or ""))
    return {"ok": True}


@app.websocket("/ws")
async def ws(websocket: WebSocket):
    await tempo_real.atender(websocket)
