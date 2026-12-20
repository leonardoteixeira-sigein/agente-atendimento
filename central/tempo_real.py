"""Avisa as telas abertas (WebSocket /ws) quando algo muda. Pode ser chamado de qualquer thread."""
from __future__ import annotations

import asyncio
import json

from fastapi import WebSocket

_clientes: set[WebSocket] = set()
_loop: asyncio.AbstractEventLoop | None = None


async def atender(ws: WebSocket) -> None:
    global _loop
    _loop = asyncio.get_running_loop()
    from .main import origem_permitida
    if not origem_permitida(ws.headers.get("origin")):
        await ws.close(code=1008)
        return
    await ws.accept()
    _clientes.add(ws)
    try:
        while True:
            await ws.receive_text()
    except Exception:  # noqa: BLE001  (desconectou)
        pass
    finally:
        _clientes.discard(ws)


async def _enviar(texto: str) -> None:
    for ws in list(_clientes):
        try:
            await ws.send_text(texto)
        except Exception:  # noqa: BLE001
            _clientes.discard(ws)


def avisar(evento: str, dados: dict | None = None) -> None:
    if _loop is None or not _clientes:
        return
    texto = json.dumps({"evento": evento, "dados": dados or {}}, ensure_ascii=False, default=str)
    try:
        asyncio.run_coroutine_threadsafe(_enviar(texto), _loop)
    except RuntimeError:
        pass
