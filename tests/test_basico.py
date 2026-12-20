import pytest
from sqlalchemy.exc import IntegrityError

from central import config
from central.modelos import Atendimento


def test_status_responde(cliente):
    r = cliente.get("/api/status")
    assert r.status_code == 200
    assert "motor" in r.json()


def test_chave_persistente():
    a = config.chave()
    b = config.chave()
    assert a == b
    assert len(a) >= 24
    assert (config.carregar().pasta_dados / "chave.txt").exists()


def test_atendimento_unico_por_origem(db):
    db.add(Atendimento(origem="movidesk", chave_externa="1", titulo="a"))
    db.commit()
    db.add(Atendimento(origem="movidesk", chave_externa="1", titulo="b"))
    with pytest.raises(IntegrityError):
        db.commit()


def test_configuracao_padrao():
    cfg = config.carregar()
    assert cfg.filas[0] == ("715347", "Contábil - Fila de atendimento")
    assert cfg.intervalo_min == 2
    assert cfg.status_ids["atendimento"] == "235758,0,1"
    assert cfg.acoes_automaticas is True
