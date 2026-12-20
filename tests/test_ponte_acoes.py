import json
import threading
import time

import pytest

from central import acoes_movidesk, config, regras
from central.modelos import AcaoMovidesk, Atendimento
from central.ponte import Ponte, PonteFalhou

PAGINA = ('<input name="__RequestVerificationToken" value="tok"><input name="Id" value="999">'
          '<input name="LastUpdate" value="2026-12-20"><input name="SendEmailSubject" value="Assunto">')


class MovideskFalso:
    """Responde como a tela do Movidesk. `falhar` = caminho que devolve erro; `status` = HTTP devolvido para tudo."""

    def __init__(self, falhar: str = "", status: int = 200):
        self.chamadas, self.falhar, self.status = [], falhar, status

    def __call__(self, metodo, caminho, dados=None):
        self.chamadas.append(caminho.split("?")[0])
        if self.status != 200:
            return {"status": self.status, "texto": ""}
        if self.falhar and caminho.startswith(self.falhar):
            return {"status": 200, "texto": json.dumps({"saved": False, "message": "recusado"})}
        if caminho.startswith("/Ticket/Edit/"):
            texto = PAGINA
        elif caminho.startswith("/Ticket/JsonGetMacros"):
            texto = json.dumps({"results": [{"id": 7, "text": "Atribuir pra mim e iniciar atendimento"},
                                            {"id": 8, "text": "Atribuir pra mim e encaminhar para a fila"}]})
        elif caminho.startswith("/Ticket/GetMacroActions"):
            texto = json.dumps([{"action": {"id": 6}, "value": {"id": 55}},
                                {"action": {"id": 12}, "value": {"description": "<p>Olá! Recebemos.</p>"}}])
        elif caminho.startswith("/Ticket/JsonGetData"):
            texto = json.dumps({"actions": {"result": [{"number": 1}]}})
        else:
            texto = json.dumps({"saved": True})
        return {"status": 200, "texto": texto}


def _md(falso):
    return acoes_movidesk.Movidesk(lambda m, c, d=None: acoes_movidesk.verificar(falso(m, c, d)))


def _atendimento(db, fila="Contábil - Fila de atendimento", responsavel="", status="Novo", **k):
    a = Atendimento(origem="movidesk", chave_externa=k.pop("chave", "71342"), titulo="t", fila=fila, filas=[fila],
                    responsavel_externo=responsavel, status_externo=status, linha="contabil", **k)
    db.add(a)
    db.commit()
    return a


# ---------- ponte ----------

def test_ponte_ida_e_volta():
    p = Ponte()
    resultado = {}
    t = threading.Thread(target=lambda: resultado.update(p.requisitar("GET", "/Ticket/Json", None, timeout=5)))
    t.start()
    pedidos = []
    for _ in range(50):
        pedidos = p.entregar()
        if pedidos:
            break
        time.sleep(0.02)
    assert pedidos[0]["caminho"] == "/Ticket/Json"
    p.responder([{"id": pedidos[0]["id"], "status": 200, "texto": "{}"}])
    t.join(2)
    assert resultado == {"status": 200, "texto": "{}"}
    assert p.conectada()


def test_ponte_timeout():
    with pytest.raises(PonteFalhou):
        Ponte().requisitar("GET", "/x", None, timeout=0.1)


# ---------- regras ----------

def test_ao_assumir_fila_time_macro(db):
    acoes = regras.ao_assumir(db, _atendimento(db), config.carregar())
    assert [a.tipo for a in acoes] == ["macro_iniciar"]


def test_ao_assumir_fila_pessoal_so_status(db):
    a = _atendimento(db, fila="Leonardo Fonseca", responsavel="Leonardo Fonseca", status="Na fila")
    acoes = regras.ao_assumir(db, a, config.carregar())
    assert [(x.tipo, x.parametros["status"]) for x in acoes] == [("status", "atendimento")]


def test_nao_assume_de_outro(db):
    assert regras.ao_assumir(db, _atendimento(db, responsavel="Fulano"), config.carregar()) == []


def test_interruptor_desliga(db):
    cfg = config.carregar()
    cfg.acoes_automaticas = False
    assert regras.ao_assumir(db, _atendimento(db), cfg) == []


def test_bootcomp_sem_acoes(db):
    a = Atendimento(origem="bootcomp", chave_externa="c1", titulo="Chat")
    db.add(a)
    db.commit()
    assert regras.ao_assumir(db, a, config.carregar()) == []


def test_ao_enviar_enfileira_resposta(db):
    acao = regras.ao_enviar(db, _atendimento(db), "Olá, siga o passo 1.")
    assert acao.tipo == "responder"
    assert acao.parametros["texto"] == "Olá, siga o passo 1."


# ---------- execução ----------

def test_macro_iniciar_executa_e_muda_status(db):
    a = _atendimento(db)
    acao = regras.ao_assumir(db, a, config.carregar())[0]
    falso = MovideskFalso()
    acoes_movidesk.executar(db, acao, _md(falso), config.carregar())
    db.refresh(a)
    assert acao.estado == "feito"
    assert a.macro_aplicada is True
    assert "/Ticket/ApplyMacro" in falso.chamadas
    assert "/Ticket/JsonSaveAction" in falso.chamadas  # saudação
    assert falso.chamadas[-1] == "/Ticket/JsonUpdateTicket"


def test_macro_nao_repete_apos_falha_status(db):
    a = _atendimento(db)
    acao = regras.ao_assumir(db, a, config.carregar())[0]
    acoes_movidesk.executar(db, acao, _md(MovideskFalso(falhar="/Ticket/JsonUpdateTicket")), config.carregar())
    db.refresh(a)
    assert acao.estado == "erro"
    assert a.macro_aplicada is True
    assert "status" in a.erro_acao
    a.status_externo = "Na fila"
    db.commit()
    assert regras.ao_assumir(db, a, config.carregar()) == []  # nada automático com a macro em erro
    acao.estado = "pendente"  # "Tentar de novo": retoma só o que faltou
    db.commit()
    falso = MovideskFalso()
    acoes_movidesk.executar(db, acao, _md(falso), config.carregar())
    assert acao.estado == "feito"
    assert "/Ticket/ApplyMacro" not in falso.chamadas
    assert "/Ticket/JsonSaveAction" not in falso.chamadas


def test_responder_envia_e_poe_aguardando(db):
    a = _atendimento(db)
    acao = regras.ao_enviar(db, a, "Resposta")
    falso = MovideskFalso()
    acoes_movidesk.executar(db, acao, _md(falso), config.carregar())
    assert acao.estado == "feito"
    assert falso.chamadas.count("/Ticket/JsonSaveAction") == 1
    assert falso.chamadas[-1] == "/Ticket/JsonUpdateTicket"


def test_sessao_expirada_nao_conclui(db):
    a = _atendimento(db, etapa="revisao")
    acao = regras.ao_enviar(db, a, "Resposta")
    acoes_movidesk.executar(db, acao, _md(MovideskFalso(status=302)), config.carregar())
    db.refresh(a)
    assert acao.estado == "erro"
    assert "sessão" in a.erro_acao.lower()
    assert a.etapa == "revisao"


def test_espelho_so_em_status_controlado(db):
    cfg = config.carregar()
    a = _atendimento(db, status="Aguardando cliente", etapa="trabalhando", macro_aplicada=True, assumido=True,
                     responsavel="Leonardo Fonseca")
    assert regras.conferir_espelho(db, cfg) == []
    a.status_externo = "Na fila"
    db.commit()
    assert [x.parametros["status"] for x in regras.conferir_espelho(db, cfg)] == ["atendimento"]


def test_espelho_nao_duplica_pendente(db):
    cfg = config.carregar()
    _atendimento(db, status="Na fila", etapa="trabalhando", macro_aplicada=True, assumido=True, responsavel="Leonardo Fonseca")
    regras.conferir_espelho(db, cfg)
    assert regras.conferir_espelho(db, cfg) == []
    assert db.query(AcaoMovidesk).count() == 1
