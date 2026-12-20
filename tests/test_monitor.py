import json
from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

from central import config, monitor, ponte
from central.acoes_movidesk import Movidesk
from central.modelos import AcaoMovidesk, Atendimento, Pacote

SEG_10H = datetime(2026, 12, 21, 10, 0, tzinfo=ZoneInfo("America/Sao_Paulo"))
DOM_10H = datetime(2026, 12, 20, 10, 0, tzinfo=ZoneInfo("America/Sao_Paulo"))


def _ticket(n, assunto, status="Novo", dono=None):
    return {"Number": n, "Id": f"id{n}", "Subject": assunto, "TicketDescription": assunto,
            "Clients": [{"name": "Ana", "path": "Prefeitura"}], "Category": "", "Urgency": {"text": "Média"},
            "SlaSolutionDate": "", "Status": status, "Owner": {"name": dono} if dono else {},
            "LastActionDate": "20/12/2026 10:00"}


class Falso:
    """Transporte falso: filas paginadas e histórico."""

    def __init__(self, paginas_por_fila: dict[str, list[list[dict]]]):
        self.paginas = paginas_por_fila
        self.caminhos = []

    def __call__(self, metodo, caminho, dados=None):
        self.caminhos.append(caminho)
        if caminho.startswith("/Ticket/Json?"):
            q = dict(p.split("=", 1) for p in caminho.split("?", 1)[1].split("&"))
            paginas = self.paginas.get(q["ViewTicketId"], [[]])
            i = int(q["Start"]) // int(q["Limit"])
            return json.dumps({"hasMore": i + 1 < len(paginas), "results": paginas[i] if i < len(paginas) else []})
        if caminho.startswith("/Ticket/JsonGetData"):
            return json.dumps({"actions": {"result": [
                {"number": 1, "createdBy": "Ana", "type": 2, "description": "<p>Detalhe do cliente</p>"}]}})
        raise AssertionError(f"caminho inesperado {caminho}")


@pytest.fixture
def cfg():
    return config.carregar()


def test_ciclo_fora_do_horario_nao_le(db, cfg):
    falso = Falso({})
    r = monitor.ciclo_movidesk(db, cfg, Movidesk(falso), DOM_10H)
    assert r == {"lido": False, "motivo": "fora do horário"}
    assert falso.caminhos == []


def test_forcar_le_fora_do_horario(db, cfg):
    falso = Falso({"715347": [[_ticket(1, "Empenho não estorna")]]})
    r = monitor.ciclo_movidesk(db, cfg, Movidesk(falso), DOM_10H, forcar=True)
    assert r["lido"] is True


def test_primeira_leitura_nao_despacha(db, cfg):
    falso = Falso({"715347": [[_ticket(1, "Empenho não estorna")]]})
    r = monitor.ciclo_movidesk(db, cfg, Movidesk(falso), SEG_10H)
    assert r["primeira_leitura"] is True
    a = db.query(Atendimento).one()
    assert a.etapa == "novo"
    assert a.historico[0]["texto"] == "Detalhe do cliente"
    assert db.query(Pacote).count() == 0
    assert db.query(AcaoMovidesk).count() == 0


def test_ciclo_pagina_e_despacha(db, cfg):
    monitor.ciclo_movidesk(db, cfg, Movidesk(Falso({"715347": [[_ticket(1, "Empenho não estorna")]]})), SEG_10H)
    falso = Falso({"715347": [[_ticket(1, "Empenho não estorna"), _ticket(2, "Liquidação de empenho com erro")],
                              [_ticket(3, "Retorno CNAB não baixa pagamento")]],
                   "1037853": [[_ticket(4, "e-Sfinge recusa remessa", dono="Leonardo Fonseca")]]})
    r = monitor.ciclo_movidesk(db, cfg, Movidesk(falso), SEG_10H)
    assert r["primeira_leitura"] is False
    assert sum(1 for c in falso.caminhos if "ViewTicketId=715347" in c) == 2
    assert len(r["novos"]) == 3
    assert db.query(Pacote).count() == 2  # 2 contábil/tesouraria; e-Sfinge (prestação) fica em novo
    assert db.query(AcaoMovidesk).filter_by(tipo="macro_iniciar").count() == 2


def test_sessao_expirada_marca_ponte(db, cfg, monkeypatch):
    p = ponte.Ponte()
    monkeypatch.setattr(ponte, "movidesk", p)

    def expirada(metodo, caminho, dados=None):
        from central.movidesk import SessaoExpirada
        raise SessaoExpirada("login")

    r = monitor.ciclo_movidesk(db, cfg, Movidesk(expirada), SEG_10H)
    assert r["lido"] is False
    assert "sessão" in r["motivo"].lower()
    assert p.sessao_expirada is True
    assert monitor.estado()["erro"]


def test_executar_acoes_em_ordem(db, cfg):
    a = Atendimento(origem="movidesk", chave_externa="9", titulo="x", linha="contabil")
    db.add(a)
    db.commit()
    db.add_all([AcaoMovidesk(atendimento_id=a.id, tipo="status", parametros={"status": "atendimento"}),
                AcaoMovidesk(atendimento_id=a.id, tipo="status", parametros={"status": "fila"})])
    db.commit()
    feitos = []

    class Md:
        def mudar_status(self, numero, status_id):
            feitos.append(status_id)

    assert monitor.executar_acoes(db, Md(), cfg) == 2
    assert feitos == [cfg.status_ids["atendimento"], cfg.status_ids["fila"]]
    assert {x.estado for x in db.query(AcaoMovidesk)} == {"feito"}
