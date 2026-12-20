"""Monitor: coleta periódica do Movidesk (pela extensão) e execução das ações pendentes. Completo na Task 10."""
from __future__ import annotations

_estado = {"ultima_leitura": 0.0, "erro": "", "ativo": False}


def estado() -> dict:
    return dict(_estado)


def iniciar_se_preciso() -> None:
    pass


def parar() -> None:
    pass


def verificar_agora() -> None:
    pass


def acordar() -> None:
    pass
