from sqlalchemy import select

from central import coleta
from central.modelos import Atendimento


def _conversa(cid="c1", msgs=None):
    msgs = msgs or [{"id": "m1", "data": "2026-12-20T10:00", "de_mim": False, "autor": "Ana",
                     "texto": "Como faço a conciliação bancária?", "tipo": "text"}]
    return {"id": cid, "contato": "Ana", "empresa": "Prefeitura X", "setor": "Contábil", "status": "open",
            "mensagens": msgs}


def _dados(conversas, abertas=None, situacao=None):
    return {"eu": "u1", "abertas": abertas if abertas is not None else [c["id"] for c in conversas],
            "conversas": conversas, "situacao": situacao or []}


def _chat(db, cid="c1"):
    return db.scalar(select(Atendimento).where(Atendimento.origem == "bootcomp", Atendimento.chave_externa == cid))


def test_chat_novo(db):
    r = coleta.processar_bootcomp(db, _dados([_conversa()]))
    a = _chat(db)
    assert len(r["novos"]) == 1
    assert a.titulo == "Chat · Ana"
    assert a.historico[0]["tipo"] == "cliente"
    assert a.linha == "tesouraria"
    assert r["acompanhar"] == ["c1"]


def test_mensagem_nova_cliente_reabre(db):
    coleta.processar_bootcomp(db, _dados([_conversa()]))
    a = _chat(db)
    a.etapa = "aguardando_cliente"
    db.commit()
    msgs = _conversa()["mensagens"] + [
        {"id": "m2", "data": "", "de_mim": True, "autor": "Leo", "texto": "Veja o passo 1", "tipo": "text"},
        {"id": "m3", "data": "", "de_mim": False, "autor": "Ana", "texto": "Não deu certo", "tipo": "text"}]
    r = coleta.processar_bootcomp(db, _dados([_conversa(msgs=msgs)]))
    db.refresh(a)
    assert a.etapa == "novo"
    assert a.cliente_respondeu is True
    assert a.id in r["cliente_respondeu"]
    assert [h["tipo"] for h in a.historico] == ["cliente", "atendente", "cliente"]


def test_encerra_quando_fechado(db):
    coleta.processar_bootcomp(db, _dados([_conversa()]))
    r = coleta.processar_bootcomp(db, _dados([], abertas=[], situacao=[{"id": "c1", "status": "closed"}]))
    assert _chat(db).etapa == "concluido"
    assert r["encerrados"] == 1


def test_encerra_quando_de_outro(db):
    coleta.processar_bootcomp(db, _dados([_conversa()]))
    coleta.processar_bootcomp(db, _dados([], abertas=[],
                                         situacao=[{"id": "c1", "status": "open", "assigned_agent_id": "u9"}]))
    assert _chat(db).etapa == "concluido"


def test_nao_encerra_sem_situacao(db):
    coleta.processar_bootcomp(db, _dados([_conversa()]))
    coleta.processar_bootcomp(db, _dados([], abertas=[]))
    assert _chat(db).etapa == "novo"


def test_erro_nao_mexe(db):
    coleta.processar_bootcomp(db, _dados([_conversa()]))
    r = coleta.processar_bootcomp(db, {"erro": "sem sessão", "situacao": [{"id": "c1", "status": "closed"}]})
    assert _chat(db).etapa == "novo"
    assert r["erro"] == "sem sessão"
