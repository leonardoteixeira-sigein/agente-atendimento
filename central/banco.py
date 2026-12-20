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
    _acrescentar_colunas()


def _acrescentar_colunas() -> None:
    """Banco criado por uma versão anterior: acrescenta as colunas novas (create_all não altera tabela existente)."""
    from sqlalchemy import inspect, text
    insp = inspect(engine)
    with engine.begin() as con:
        for tabela in Base.metadata.sorted_tables:
            if not insp.has_table(tabela.name):
                continue
            existentes = {c["name"] for c in insp.get_columns(tabela.name)}
            for coluna in tabela.columns:
                if coluna.name in existentes:
                    continue
                tipo = coluna.type.compile(dialect=engine.dialect)
                padrao = coluna.default.arg if coluna.default is not None and not callable(coluna.default.arg) else None
                sufixo = f" DEFAULT {int(padrao) if isinstance(padrao, bool) else repr(padrao)}" if padrao is not None else ""
                con.execute(text(f'ALTER TABLE "{tabela.name}" ADD COLUMN "{coluna.name}" {tipo}{sufixo}'))
