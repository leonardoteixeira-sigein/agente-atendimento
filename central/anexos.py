"""Anexos da conversa: o técnico manda prints, PDFs e textos para o agente analisar.

Ficam só no computador, em dados/anexos/<atendimento>/, e não entram na base de conhecimento.
O agente local recebe os caminhos e a permissão de ler essa pasta (--add-dir).
"""
from __future__ import annotations

import base64
import binascii
import re
import uuid
from pathlib import Path

from . import config

TIPOS = {
    ".png": "imagem", ".jpg": "imagem", ".jpeg": "imagem", ".gif": "imagem", ".webp": "imagem",
    ".pdf": "pdf",
    ".txt": "texto", ".csv": "texto", ".xml": "texto", ".json": "texto", ".log": "texto", ".md": "texto",
}
LIMITE_MB = 10
LIMITE_BYTES = LIMITE_MB * 1024 * 1024
MAXIMO_POR_MENSAGEM = 5


class AnexoRecusado(ValueError):
    pass


def pasta(aid: str) -> Path:
    return config.carregar().pasta_dados / "anexos" / aid


def _nome_simples(nome: str) -> str:
    base = re.split(r"[\\/]", str(nome or ""))[-1].strip().strip(".")
    base = re.sub(r"[^\w.\- ]", "_", base)[:80]
    return base or "anexo"


def guardar(aid: str, itens: list[dict]) -> list[dict]:
    """Confere todos os anexos antes de gravar qualquer um; devolve o que vai na mensagem."""
    itens = list(itens or [])
    if len(itens) > MAXIMO_POR_MENSAGEM:
        raise AnexoRecusado(f"Mande no máximo {MAXIMO_POR_MENSAGEM} anexos por mensagem.")
    prontos = []
    for item in itens:
        nome = _nome_simples(item.get("nome"))
        ext = Path(nome).suffix.lower()
        if ext not in TIPOS:
            raise AnexoRecusado(f"O tipo de “{nome}” não é aceito. Use imagem (PNG, JPG), PDF ou texto "
                                "(TXT, CSV, XML, JSON, LOG).")
        try:
            dados = base64.b64decode(str(item.get("dados") or ""), validate=True)
        except (binascii.Error, ValueError):
            raise AnexoRecusado(f"Não consegui ler “{nome}”.") from None
        if not dados:
            raise AnexoRecusado(f"“{nome}” está vazio.")
        if len(dados) > LIMITE_BYTES:
            raise AnexoRecusado(f"“{nome}” passa de {LIMITE_MB} MB.")
        prontos.append((nome, ext, dados))
    destino = pasta(aid)
    salvos = []
    for nome, ext, dados in prontos:
        destino.mkdir(parents=True, exist_ok=True)
        arquivo = f"{uuid.uuid4().hex[:8]}-{nome}"
        (destino / arquivo).write_bytes(dados)
        salvos.append({"nome": nome, "arquivo": arquivo, "tipo": TIPOS[ext], "tamanho": len(dados)})
    return salvos


def caminho(aid: str, arquivo: str) -> Path | None:
    """Caminho do anexo, só se for um arquivo dentro da pasta do atendimento."""
    base = pasta(aid).resolve()
    alvo = (base / arquivo).resolve()
    if alvo.parent != base or not alvo.is_file():
        return None
    return alvo


def absolutos(aid: str, anexos: list[dict] | None) -> list[str]:
    return [str(pasta(aid).resolve() / x["arquivo"]) for x in anexos or [] if x.get("arquivo")]


def pasta_se_existir(aid: str) -> str:
    p = pasta(aid)
    return str(p.resolve()) if p.is_dir() else ""
