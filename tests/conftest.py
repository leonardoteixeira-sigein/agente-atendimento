import os

os.environ["CENTRAL_SEM_ENV"] = "1"  # antes de importar a Central: não ler o .env real

import pytest
from fastapi.testclient import TestClient

from central import banco, config


@pytest.fixture(autouse=True)
def ambiente(tmp_path, monkeypatch):
    """Cada teste usa banco em memória e pasta de dados própria."""
    monkeypatch.setenv("CENTRAL_PASTA_DADOS", str(tmp_path))
    monkeypatch.setenv("CENTRAL_SEM_MONITOR", "1")
    config.recarregar()
    banco.usar_banco("sqlite://")
    banco.criar_tabelas()
    yield


@pytest.fixture
def db():
    s = banco.SessionLocal()
    try:
        yield s
    finally:
        s.close()


@pytest.fixture
def cliente():
    from central.main import app
    with TestClient(app) as c:
        yield c


@pytest.fixture
def chave():
    return config.chave()
