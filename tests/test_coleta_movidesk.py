import json
from pathlib import Path

import pytest
from sqlalchemy import select

from central import coleta, movidesk
from central.modelos import Atendimento

DADOS = json.loads((Path(__file__).parent / "dados" / "ticket_json.json").read_text(encoding="utf-8"))
FILA = "Contábil - Fila de atendimento"


def _tickets(numeros=None):
    itens = [i for i in DADOS["results"] if numeros is None or i["Number"] in numeros]
    return [movidesk.normalizar(i, FILA) for i in itens]


def _por_numero(db, n):
    return db.scalar(select(Atendimento).where(Atendimento.origem == "movidesk", Atendimento.chave_externa == str(n)))


def test_normalizar_campos():
    t = movidesk.normalizar(DADOS["results"][0], FILA)
    assert t["numero"] == "71342"
    assert t["movidesk_id"] == "a1"
    assert t["solicitante"] == "Maria Souza — Prefeitura de Exemplo"
    assert t["prazo"].startswith("2026-12-21T13:30")
    assert t["filas"] == [FILA]


def test_primeira_leitura(db):
    r = coleta.processar_movidesk(db, _tickets(), "Leonardo Fonseca")
    assert r["primeira_leitura"] is True
    assert len(r["novos"]) == 3
    assert all(a.etapa == "novo" for a in db.scalars(select(Atendimento)))


def test_segunda_leitura_nao_e_primeira(db):
    coleta.processar_movidesk(db, _tickets([71342]), "Leonardo Fonseca")
    r = coleta.processar_movidesk(db, _tickets(), "Leonardo Fonseca")
    assert r["primeira_leitura"] is False
    assert len(r["novos"]) == 2


def test_nao_duplica(db):
    coleta.processar_movidesk(db, _tickets(), "Leonardo Fonseca")
    coleta.processar_movidesk(db, _tickets(), "Leonardo Fonseca")
    assert len(db.scalars(select(Atendimento)).all()) == 3


def test_some_e_volta(db):
    coleta.processar_movidesk(db, _tickets(), "Leonardo Fonseca")
    a = _por_numero(db, 71330)
    a.rascunho = "rascunho guardado"
    db.commit()
    coleta.processar_movidesk(db, _tickets([71342, 71338]), "Leonardo Fonseca")
    db.refresh(a)
    assert a.saiu_da_fila is True
    assert a.etapa != "concluido"
    r = coleta.processar_movidesk(db, _tickets(), "Leonardo Fonseca")
    db.refresh(a)
    assert a.saiu_da_fila is False
    assert a.rascunho == "rascunho guardado"
    assert r["novos"] == []


def test_ausente_duas_vezes_conclui(db):
    coleta.processar_movidesk(db, _tickets(), "Leonardo Fonseca")
    coleta.processar_movidesk(db, _tickets([71342, 71338]), "Leonardo Fonseca")
    coleta.processar_movidesk(db, _tickets([71342, 71338]), "Leonardo Fonseca")
    assert _por_numero(db, 71330).etapa == "concluido"


def test_removido_nao_volta(db):
    coleta.processar_movidesk(db, _tickets(), "Leonardo Fonseca")
    a = _por_numero(db, 71342)
    a.removido = True
    db.commit()
    r = coleta.processar_movidesk(db, _tickets(), "Leonardo Fonseca")
    db.refresh(a)
    assert a.removido is True
    assert a.id not in r["novos"] + r["atualizados"]


def test_cliente_respondeu(db):
    coleta.processar_movidesk(db, _tickets(), "Leonardo Fonseca")
    a = _por_numero(db, 71338)
    a.etapa, a.status_externo = "aguardando_cliente", "Aguardando cliente"
    db.commit()
    itens = [dict(i) for i in DADOS["results"]]
    itens[1]["LastActionDate"] = "20/12/2026 15:00"
    itens[1]["Status"] = "Aguardando cliente"
    r = coleta.processar_movidesk(db, [movidesk.normalizar(i, FILA) for i in itens], "Leonardo Fonseca")
    db.refresh(a)
    # só a data mudou: pode ser a nossa própria resposta; quem decide é o histórico (monitor)
    assert a.etapa == "aguardando_cliente"
    assert a.id in r["conferir_resposta"]
    itens[1]["Status"] = "Em atendimento"
    r = coleta.processar_movidesk(db, [movidesk.normalizar(i, FILA) for i in itens], "Leonardo Fonseca")
    db.refresh(a)
    assert a.etapa == "novo"
    assert a.cliente_respondeu is True
    assert a.id in r["cliente_respondeu"]


def test_triagem_aplicada(db):
    coleta.processar_movidesk(db, _tickets(), "Leonardo Fonseca")
    assert _por_numero(db, 71342).linha == "contabil"
    assert _por_numero(db, 71338).linha == "tesouraria"
    assert _por_numero(db, 71330).linha == "prestacao"


@pytest.mark.parametrize("status", [301, 302, 303, 307, 401, 403])
def test_redirect_login(status):
    with pytest.raises(movidesk.SessaoExpirada):
        movidesk.verificar_resposta(status, "")


def test_pagina_de_login_e_sessao_expirada():
    with pytest.raises(movidesk.SessaoExpirada):
        movidesk.verificar_resposta(200, '<html><form action="/Account/Login">')


def test_erro_http():
    with pytest.raises(movidesk.FalhaMovidesk):
        movidesk.verificar_resposta(500, "")


def test_acoes_lista_tipos():
    dados = {"actions": {"result": [
        {"number": 1, "createdBy": {"name": "Maria Souza"}, "type": 2, "content": "<p>Não consigo estornar</p>"},
        {"number": 2, "createdBy": {"name": "Leonardo Fonseca"}, "type": 2, "content": "Olá, veja o passo 1"},
        {"number": 3, "createdBy": {"name": "Leonardo Fonseca"}, "type": 1, "content": "nota interna"},
    ]}}
    h = movidesk.acoes_lista(dados, {"Leonardo Fonseca"})
    assert [x["tipo"] for x in h] == ["cliente", "atendente", "interna"]
    assert h[0]["texto"] == "Não consigo estornar"
