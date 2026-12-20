"""Banco SQLite da Central (dados/central.db)."""
from __future__ import annotations

from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from sqlalchemy.pool import StaticPool

from . import config


class Base(DeclarativeBase):
    pass


engine = None
SessionLocal = sessionmaker(expire_on_commit=False)


def usar_banco(url: str | None = None) -> None:
    """Liga a Central a um banco. Sem url: dados/central.db. 'sqlite://' = memória (testes)."""
    global engine
    if url is None:
        pasta = config.carregar().pasta_dados
        pasta.mkdir(parents=True, exist_ok=True)
        url = f"sqlite:///{(pasta / 'central.db').as_posix()}"
    opcoes = {"connect_args": {"check_same_thread": False}}
    if url in ("sqlite://", "sqlite:///:memory:"):
        opcoes["poolclass"] = StaticPool
    engine = create_engine(url, **opcoes)

    @event.listens_for(engine, "connect")
    def _pragmas(conexao, _):
        cur = conexao.cursor()
        cur.execute("PRAGMA journal_mode=WAL")
        cur.execute("PRAGMA busy_timeout=5000")
        cur.close()

    SessionLocal.configure(bind=engine)


def criar_tabelas() -> None:
    from . import modelos  # noqa: F401  (registra as tabelas)
    if engine is None:
        usar_banco()
    Base.metadata.create_all(engine)
