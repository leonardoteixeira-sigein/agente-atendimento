"""Testes que reproduzem os achados da revisão final (um por achado crítico/importante)."""
import json
import sys
import threading
import time
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace
from zoneinfo import ZoneInfo

from central import acoes_movidesk, banco, coleta, config, monitor, ponte, regras, trabalho
from central.acoes_movidesk import Movidesk
from central.modelos import AcaoMovidesk, Atendimento, Caso, Pacote
from tests.test_ponte_acoes import MovideskFalso, _atendimento, _md

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "agente_local"))
import agente  # noqa: E402

SEG_10H = datetime(2026, 12, 21, 10, 0, tzinfo=ZoneInfo("America/Sao_Paulo"))
EU = "Leonardo Fonseca"


def _ticket(n, assunto, status="Novo", dono=None, ultima="20/12/2026 10:00"):
    return {"Number": n, "Id": f"id{n}", "Subject": assunto, "TicketDescription": assunto,
            "Clients": [{"name": "Ana", "path": "Prefeitura"}], "Category": "", "Urgency": {"text": "Média"},
            "SlaSolutionDate": "", "Status": status, "Owner": {"name": dono} if dono else {},
            "LastActionDate": ultima}


class Filas:
    """Transporte falso: filas por visão e o histórico (último autor público configurável)."""

    def __init__(self, filas, autor_ultima="Ana"):
        self.filas, self.autor = filas, autor_ultima
        self.sujo_durante_transporte = False
        self.db = None

    def __call__(self, metodo, caminho, dados=None):
        if self.db is not None and (self.db.dirty or self.db.new or self.db.info.get("gravou_sem_commit")):
            self.sujo_durante_transporte = True
        if caminho.startswith("/Ticket/Json?"):
            q = dict(p.split("=", 1) for p in caminho.split("?", 1)[1].split("&"))
            return json.dumps({"hasMore": False, "results": self.filas.get(q["ViewTicketId"], [])})
        if caminho.startswith("/Ticket/JsonGetData"):
            return json.dumps({"actions": {"result": [
                {"number": 1, "createdBy": "Ana", "type": 2, "description": "<p>Pedido</p>"},
                {"number": 2, "createdBy": self.autor, "type": 2, "description": "<p>Última</p>"}]}})
        raise AssertionError(caminho)


def _cfg():
    return config.carregar()


# ---------- Crítico 1: primeira leitura e espelho ----------

def test_primeira_leitura_nao_muda_status(db):
    f = Filas({"1037853": [_ticket(1, "Empenho não estorna", status="Em atendimento", dono=EU)]})
    r = monitor.ciclo_movidesk(db, _cfg(), Movidesk(f), SEG_10H)
    assert r["primeira_leitura"] is True
    assert db.query(AcaoMovidesk).count() == 0


def test_espelho_respeita_status_posto_a_mao(db):
    a = _atendimento(db, fila=EU, responsavel=EU, status="Em atendimento", etapa="novo")
    assert regras.conferir_espelho(db, _cfg()) == []
    a.assumido = True
    db.commit()
    assert regras.conferir_espelho(db, _cfg()) == []  # etapa novo não empurra "Na fila"


# ---------- Crítico 2: a própria resposta não volta como "cliente respondeu" ----------

def _aguardando(db, chave="5"):
    a = Atendimento(origem="movidesk", chave_externa=chave, movidesk_id="id" + chave, titulo="Empenho",
                    linha="contabil", etapa="aguardando_cliente", fila=EU, status_externo="Aguardando cliente",
                    ultima_acao_data="20/12/2026 10:00", texto_enviado="Olá!")
    db.add(a)
    db.commit()
    return a


def test_resposta_propria_nao_volta_como_cliente(db):
    a = _aguardando(db)
    f = Filas({"1037853": [_ticket(5, "Empenho", status="Aguardando cliente", ultima="20/12/2026 10:05")]},
              autor_ultima=EU)
    r = monitor.ciclo_movidesk(db, _cfg(), Movidesk(f), SEG_10H)
    db.refresh(a)
    assert a.etapa == "aguardando_cliente"
    assert r["cliente_respondeu"] == []
    assert db.query(Pacote).count() == 0


def test_cliente_respondeu_pelo_historico(db):
    a = _aguardando(db)
    f = Filas({"1037853": [_ticket(5, "Empenho", status="Aguardando cliente", ultima="20/12/2026 11:00")]},
              autor_ultima="Ana")
    monitor.ciclo_movidesk(db, _cfg(), Movidesk(f), SEG_10H)
    db.refresh(a)
    assert a.etapa != "aguardando_cliente"
    assert a.cliente_respondeu is True


def test_resposta_ainda_nao_feita_nao_vira_cliente_respondeu(db):
    a = _aguardando(db)
    db.add(AcaoMovidesk(atendimento_id=a.id, tipo="responder", parametros={"texto": "x"}, estado="erro"))
    db.commit()
    r = coleta.processar_movidesk(db, [{**_norm(5, "Em atendimento")}], EU)
    db.refresh(a)
    assert a.etapa == "aguardando_cliente"
    assert r["cliente_respondeu"] == []


def _norm(n, status):
    from central import movidesk
    return movidesk.normalizar(_ticket(n, "Empenho", status=status), EU)


# ---------- Importante 3: POST não é reentregue ----------

def test_post_nao_e_reentregue():
    p = ponte.Ponte()
    p.REENTREGA = 0
    t = threading.Thread(target=lambda: _ignora(lambda: p.requisitar("POST", "/Ticket/JsonSaveAction", [("a", "b")],
                                                                     timeout=1)))
    t.start()
    primeira = []
    for _ in range(50):
        primeira = p.entregar()
        if primeira:
            break
        time.sleep(0.02)
    time.sleep(0.05)
    assert len(primeira) == 1
    assert p.entregar() == []
    t.join(3)


def _ignora(fn):
    try:
        fn()
    except ponte.PonteFalhou:
        pass


# ---------- Importante 4: macro marcada antes da saudação ----------

def test_saudacao_falha_nao_reaplica_macro(db):
    a = _atendimento(db)
    acao = regras.ao_assumir(db, a, _cfg())[0]
    acoes_movidesk.executar(db, acao, _md(MovideskFalso(falhar="/Ticket/JsonSaveAction")), _cfg())
    db.refresh(a)
    assert a.macro_aplicada is True
    assert acao.estado == "erro"
    assert regras.ao_assumir(db, a, _cfg()) == []


# ---------- Importante 5: tentar de novo, sessão expirada, envio duplo ----------

def test_sessao_expirada_nao_queima_acoes(db, monkeypatch):
    p = ponte.Ponte()
    p.sessao_expirada = True
    monkeypatch.setattr(ponte, "movidesk", p)
    a = _atendimento(db)
    db.add(AcaoMovidesk(atendimento_id=a.id, tipo="status", parametros={"status": "atendimento"}))
    db.commit()
    assert monitor.executar_acoes(db, _md(MovideskFalso()), _cfg()) == 0
    assert db.query(AcaoMovidesk).one().estado == "pendente"


def test_tentar_de_novo_retoma_so_o_status(db):
    a = _atendimento(db, etapa="aguardando_cliente")
    acao = AcaoMovidesk(atendimento_id=a.id, tipo="responder", parametros={"texto": "Olá!"})
    db.add(acao)
    db.commit()
    falso = MovideskFalso(falhar="/Ticket/JsonUpdateTicket")
    acoes_movidesk.executar(db, acao, _md(falso), _cfg())
    assert acao.estado == "erro"
    falso2 = MovideskFalso()
    acao.estado = "pendente"
    db.commit()
    acoes_movidesk.executar(db, acao, _md(falso2), _cfg())
    assert acao.estado == "feito"
    assert "/Ticket/JsonSaveAction" not in falso2.chamadas


def test_rota_tentar_e_enviar_duplo(cliente):
    db = banco.SessionLocal()
    a = Atendimento(origem="movidesk", chave_externa="77", titulo="t", linha="contabil", etapa="revisao",
                    rascunho="Olá!")
    db.add(a)
    db.commit()
    aid = a.id
    assert cliente.post(f"/api/atendimentos/{aid}/enviar", json={"texto": "Olá!"}).status_code == 200
    assert cliente.post(f"/api/atendimentos/{aid}/enviar", json={"texto": "Olá!"}).status_code == 409
    acao = db.query(AcaoMovidesk).one()
    acao.estado = "erro"
    db.commit()
    d = cliente.get(f"/api/atendimentos/{aid}").json()
    assert d["acao_com_erro"] == acao.id
    assert cliente.post(f"/api/acoes/{acao.id}/tentar").status_code == 200
    db.refresh(acao)
    assert acao.estado == "pendente"
    db.close()


# ---------- Importante 6: nada sujo na sessão enquanto espera a extensão ----------

def test_historico_sem_transacao_aberta_durante_transporte(db):
    monitor.ciclo_movidesk(db, _cfg(), Movidesk(Filas({"715347": [_ticket(1, "Empenho")]})), SEG_10H)
    from sqlalchemy import event
    event.listen(db, "after_flush", lambda s, c: s.info.__setitem__("gravou_sem_commit", True))
    event.listen(db, "after_commit", lambda s: s.info.__setitem__("gravou_sem_commit", False))
    event.listen(db, "after_rollback", lambda s: s.info.__setitem__("gravou_sem_commit", False))
    f = Filas({"715347": [_ticket(1, "Empenho", ultima="20/12/2026 11:00"), _ticket(2, "Liquidação"),
                          _ticket(3, "Reserva")]})
    f.db = db
    monitor.ciclo_movidesk(db, _cfg(), Movidesk(f), SEG_10H)
    assert f.sujo_durante_transporte is False


# ---------- Importante 7: ausência numa leitura ----------

def test_aguardando_ausente_uma_vez_continua(db):
    a = _aguardando(db)
    coleta.processar_movidesk(db, [_norm(9, "Novo")], EU)
    db.refresh(a)
    assert a.etapa == "aguardando_cliente"
    coleta.processar_movidesk(db, [_norm(9, "Novo")], EU)
    db.refresh(a)
    assert a.etapa == "concluido"
    coleta.processar_movidesk(db, [_norm(5, "Aguardando cliente")], EU)
    db.refresh(a)
    assert a.etapa == "aguardando_cliente"


def test_leitura_vazia_nao_conta_ausencia(db):
    a = _aguardando(db)
    coleta.processar_movidesk(db, [], EU)
    coleta.processar_movidesk(db, [], EU)
    db.refresh(a)
    assert a.etapa == "aguardando_cliente"
    assert a.ausencias == 0


# ---------- Importante 8 e 9: agente local ----------

CFG = agente.Config(claude="claude.exe", modelo="sonnet", pasta=Path("."))
PACOTE = {"pacote_id": "p1", "tipo": "conversa", "sessao": "", "contrato": {"type": "object"},
          "agente": {"linha": "contabil", "instrucoes": "x"}, "atendimento": {}}


def _saida(result, erro=False, structured=None, sessao="s1"):
    d = {"result": result, "is_error": erro, "session_id": sessao}
    if structured is not None:
        d["structured_output"] = structured
    return SimpleNamespace(returncode=1 if erro else 0, stderr="", stdout=json.dumps(d))


def test_texto_com_rate_limit_nao_e_limite(tmp_path):
    saida = _saida("O cliente bateu no rate limit da API", structured={"resposta": "rate limit da API"})
    r = agente.rodar(PACOTE, CFG._replace(pasta=tmp_path), executar=lambda *a, **k: saida)
    assert r["resultado"] == {"resposta": "rate limit da API"}


def test_erro_do_cli_vira_erro_legivel_sem_segunda_chamada(tmp_path):
    n = {"c": 0}

    def ex(*a, **k):
        n["c"] += 1
        return _saida("Invalid API key · Please run /login", erro=True)

    r = agente.rodar(PACOTE, CFG._replace(pasta=tmp_path), executar=ex)
    assert n["c"] == 1
    assert "login" in r["erro"]


def test_422_sem_sessao_fecha_o_pacote(monkeypatch):
    posts = []

    def http(cfg, metodo, caminho, corpo=None):
        if metodo == "GET":
            return 200, {"pacote": PACOTE}
        posts.append(corpo)
        if "erro" in corpo:
            return 200, {"ok": True}
        return 422, {"detail": "faltou campo"}

    monkeypatch.setattr(agente, "_http", http)
    monkeypatch.setattr(agente, "rodar", lambda p, c: {"pacote_id": "p1", "resultado": {}})
    agente.processar_um(CFG)
    assert "erro" in posts[-1]


# ---------- Importante 10: só a própria máquina ----------

def test_host_estranho_recusado(cliente):
    assert cliente.get("/api/status", headers={"Host": "atacante.com"}).status_code == 400


def test_origem_estranha_nao_altera(cliente):
    r = cliente.post("/api/casos", json={"linha": "contabil", "problema": "p", "solucao": "s"},
                     headers={"Origin": "https://atacante.com"})
    assert r.status_code == 403
    r = cliente.post("/api/casos", json={"linha": "contabil", "problema": "p", "solucao": "s"},
                     headers={"Origin": "http://127.0.0.1:8000"})
    assert r.status_code == 200


# ---------- Importante 11: lição passa pela LGPD ----------

def test_licao_anonimizada(db):
    a = Atendimento(origem="movidesk", chave_externa="8", titulo="t", linha="contabil", solicitante="Maria Souza")
    db.add(a)
    db.commit()
    p = trabalho.pedir(db, a, "licao")
    trabalho.receber_resultado(db, {"pacote_id": p.id, "resultado": {
        "problema": "Maria Souza (CPF 123.456.789-09) não estorna", "solucao": "Estornar.", "linha": "contabil"}})
    c = db.query(Caso).one()
    assert "Maria" not in c.problema and "123.456" not in c.problema


def test_sem_resposta_da_extensao_e_falha():
    import pytest

    from central import movidesk
    with pytest.raises(movidesk.FalhaMovidesk, match="incerto"):
        movidesk.verificar_resposta(0, "A aba recarregou; resultado incerto.")


def test_banco_antigo_ganha_colunas_novas(tmp_path):
    import sqlite3

    arq = tmp_path / "velho.db"
    with sqlite3.connect(arq) as c:
        c.execute("CREATE TABLE atendimentos (id VARCHAR(12) PRIMARY KEY, origem VARCHAR(20))")
    banco.usar_banco(f"sqlite:///{arq.as_posix()}")
    banco.criar_tabelas()
    with sqlite3.connect(arq) as c:
        colunas = {r[1] for r in c.execute("PRAGMA table_info(atendimentos)")}
    assert {"assumido", "etapa_anterior"} <= colunas
