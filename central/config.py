"""Configuração da Central: valores do .env com padrões do piloto. O que a tela muda fica na tabela `ajustes`."""
from __future__ import annotations

import os
import secrets
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

RAIZ = Path(__file__).resolve().parent.parent
if not os.environ.get("CENTRAL_SEM_ENV"):  # os testes não leem o .env da máquina
    load_dotenv(RAIZ / ".env")


def _filas(texto: str) -> list[tuple[str, str]]:
    saida = []
    for parte in (texto or "").split(","):
        if ":" in parte:
            visao, nome = parte.split(":", 1)
            if visao.strip() and nome.strip():
                saida.append((visao.strip(), nome.strip()))
    return saida


def _bool(v: str | None, padrao: bool) -> bool:
    if v is None or v == "":
        return padrao
    return v.strip().lower() in ("1", "sim", "true", "yes", "on")


@dataclass
class Config:
    pasta_dados: Path
    ambiente: str = "desenvolvimento"
    movidesk_url: str = "https://atendimentocloud.movidesk.com"
    filas: list[tuple[str, str]] = field(default_factory=list)
    horario: str = "08:30-12:00,13:00-17:30"
    dias: str = "1-5"
    intervalo_min: int = 2
    meu_nome_movidesk: str = "Leonardo Fonseca"
    macro_iniciar: str = "ATRIBUIR PRA MIM E INICIAR ATENDIMENTO"
    macro_encaminhar: str = "ATRIBUIR PRA MIM E ENCAMINHAR PARA A FILA"
    status_nomes: dict[str, str] = field(default_factory=dict)
    status_ids: dict[str, str] = field(default_factory=dict)
    acoes_automaticas: bool = True
    enviar_saudacao: bool = True
    claude_caminho: str = ""
    claude_modelo: str = "sonnet"
    central_url: str = "http://127.0.0.1:8000"


_atual: Config | None = None


def recarregar() -> Config:
    global _atual
    e = os.environ.get
    pasta = Path(e("CENTRAL_PASTA_DADOS") or (RAIZ / "dados"))
    _atual = Config(
        pasta_dados=pasta,
        ambiente=e("AMBIENTE", "desenvolvimento"),
        movidesk_url=e("MOVIDESK_URL", "https://atendimentocloud.movidesk.com").rstrip("/"),
        filas=_filas(e("MOVIDESK_FILAS", "715347:Contábil - Fila de atendimento,1037853:Leonardo Fonseca")),
        horario=e("MOVIDESK_HORARIO", "08:30-12:00,13:00-17:30"),
        dias=e("MOVIDESK_DIAS", "1-5"),
        intervalo_min=int(e("MOVIDESK_INTERVALO_MIN", "2")),
        meu_nome_movidesk=e("MOVIDESK_MEU_NOME", "Leonardo Fonseca"),
        macro_iniciar=e("MOVIDESK_MACRO_INICIAR", "ATRIBUIR PRA MIM E INICIAR ATENDIMENTO"),
        macro_encaminhar=e("MOVIDESK_MACRO_ENCAMINHAR", "ATRIBUIR PRA MIM E ENCAMINHAR PARA A FILA"),
        status_nomes={
            "atendimento": e("MOVIDESK_STATUS_ATENDIMENTO", "Em atendimento"),
            "aguardando": e("MOVIDESK_STATUS_AGUARDANDO", "Aguardando cliente"),
            "fila": e("MOVIDESK_STATUS_FILA", "Na fila"),
        },
        status_ids={
            "atendimento": e("MOVIDESK_STATUS_ATENDIMENTO_ID", "235758,0,1"),
            "aguardando": e("MOVIDESK_STATUS_AGUARDANDO_ID", "81611,60323,2"),
            "fila": e("MOVIDESK_STATUS_FILA_ID", "235776,0,1"),
        },
        acoes_automaticas=_bool(e("ACOES_AUTOMATICAS"), True),
        enviar_saudacao=_bool(e("MOVIDESK_ENVIAR_SAUDACAO"), True),
        claude_caminho=e("CLAUDE_CAMINHO") or str(Path.home() / ".local" / "bin" / "claude.exe"),
        claude_modelo=e("CLAUDE_MODELO", "sonnet"),
        central_url=e("CENTRAL_URL", "http://127.0.0.1:8000").rstrip("/"),
    )
    return _atual


def carregar() -> Config:
    return _atual or recarregar()


def chave() -> str:
    """Chave da extensão e do agente local (gerada uma vez, guardada em dados/chave.txt)."""
    pasta = carregar().pasta_dados
    pasta.mkdir(parents=True, exist_ok=True)
    arq = pasta / "chave.txt"
    if arq.exists():
        valor = arq.read_text(encoding="utf-8").strip()
        if valor:
            return valor
    valor = secrets.token_urlsafe(24)
    arq.write_text(valor, encoding="utf-8")
    return valor
