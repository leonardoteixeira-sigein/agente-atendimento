from datetime import timedelta

from central import banco
from central.modelos import AcaoMovidesk, Atendimento, Caso, Pacote, agora


def _criar(origem="movidesk", chave="71342", **k):
    db = banco.SessionLocal()
    a = Atendimento(origem=origem, chave_externa=chave, titulo=k.pop("titulo", "Saldo bloqueado"),
                    linha=k.pop("linha", "contabil"), etapa=k.pop("etapa", "revisao"),
                    rascunho=k.pop("rascunho", "Olá! Faça X."),
                    historico=[{"id": "1", "tipo": "cliente", "autor": "Ana", "texto": "Saldo bloqueado"}], **k)
    db.add(a)
    db.commit()
    aid = a.id
    db.close()
    return aid


def _db():
    return banco.SessionLocal()


def test_lista_e_detalhe(cliente):
    aid = _criar()
    lista = cliente.get("/api/atendimentos").json()
    assert [x["id"] for x in lista] == [aid]
    d = cliente.get(f"/api/atendimentos/{aid}").json()
    assert d["historico"][0]["texto"] == "Saldo bloqueado"
    assert d["link"].endswith("/Ticket/Edit/71342")
    assert d["mensagens"] == []


def test_filtro_por_origem(cliente):
    _criar()
    _criar(origem="bootcomp", chave="c1")
    assert len(cliente.get("/api/atendimentos?origem=bootcomp").json()) == 1


def test_enviar_movidesk_enfileira_e_aprende(cliente):
    aid = _criar()
    r = cliente.post(f"/api/atendimentos/{aid}/enviar", json={"texto": "Olá! Faça X e Y."})
    assert r.status_code == 200
    db = _db()
    a = db.get(Atendimento, aid)
    assert a.etapa == "aguardando_cliente"
    assert a.texto_enviado == "Olá! Faça X e Y."
    assert db.query(AcaoMovidesk).filter_by(atendimento_id=aid, tipo="responder").count() == 1
    assert db.query(Caso).count() == 1


def test_enviar_bootcomp_sem_acao(cliente):
    aid = _criar(origem="bootcomp", chave="c1")
    cliente.post(f"/api/atendimentos/{aid}/enviar", json={"texto": "Olá!"})
    db = _db()
    assert db.get(Atendimento, aid).etapa == "aguardando_cliente"
    assert db.query(AcaoMovidesk).count() == 0


def test_salvar_conclui_e_aprende(cliente):
    aid = _criar()
    cliente.post(f"/api/atendimentos/{aid}/salvar", json={"texto": "Olá! Faça X."})
    db = _db()
    assert db.get(Atendimento, aid).etapa == "concluido"
    assert db.query(Caso).count() == 1


def test_ajuste_cria_pacote(cliente):
    aid = _criar()
    cliente.post(f"/api/atendimentos/{aid}/ajuste", json={"pedido": "Mais curto"})
    db = _db()
    p = db.query(Pacote).one()
    assert p.tipo == "ajuste"
    assert p.conteudo["pedido_do_usuario"] == "Mais curto"
    assert db.get(Atendimento, aid).etapa == "trabalhando"


def test_mensagem_cria_conversa(cliente):
    aid = _criar()
    cliente.post(f"/api/atendimentos/{aid}/mensagem", json={"texto": "Usa bloqueio por fonte?"})
    d = cliente.get(f"/api/atendimentos/{aid}").json()
    assert d["mensagens"][0]["autor"] == "voce"
    assert _db().query(Pacote).one().tipo == "conversa"


def test_gerar_forca_prestacao(cliente):
    aid = _criar(linha="prestacao", etapa="novo", rascunho="")
    r = cliente.post(f"/api/atendimentos/{aid}/gerar").json()
    assert r["caminho"] == "agente"


def test_trocar_linha(cliente):
    aid = _criar()
    cliente.post(f"/api/atendimentos/{aid}/linha", json={"linha": "tesouraria"})
    assert _db().get(Atendimento, aid).linha == "tesouraria"
    assert cliente.post(f"/api/atendimentos/{aid}/linha", json={"linha": "xyz"}).status_code == 422


def test_removido_some_da_lista(cliente):
    aid = _criar()
    cliente.delete(f"/api/atendimentos/{aid}")
    assert cliente.get("/api/atendimentos").json() == []


def test_concluido_antigo_some(cliente):
    aid = _criar(etapa="concluido")
    db = _db()
    a = db.get(Atendimento, aid)
    a.concluido_em = agora() - timedelta(days=2)
    db.commit()
    assert cliente.get("/api/atendimentos").json() == []


def test_casos_crud(cliente):
    r = cliente.post("/api/casos", json={"linha": "contabil", "problema": "CPF 123.456.789-09 bloqueio",
                                         "solucao": "Desbloquear."})
    cid = r.json()["id"]
    assert "123.456" not in cliente.get("/api/casos").json()[0]["problema"]
    cliente.put(f"/api/casos/{cid}", json={"ativo": False, "solucao": "Novo texto"})
    c = cliente.get("/api/casos").json()[0]
    assert c["ativo"] is False and c["solucao"] == "Novo texto"
    cliente.delete(f"/api/casos/{cid}")
    assert cliente.get("/api/casos").json() == []


def test_config_persiste(cliente):
    r = cliente.put("/api/config", json={"intervalo_min": 5, "acoes_automaticas": False})
    assert r.status_code == 200
    c = cliente.get("/api/config").json()
    assert c["intervalo_min"] == 5
    assert c["acoes_automaticas"] is False
    assert c["chave"]


def test_agentes(cliente):
    ags = cliente.get("/api/agentes").json()
    assert [a["linha"] for a in ags] == ["contabil", "tesouraria", "planejamento", "prestacao"]
    assert "instrucoes" in ags[0]


def test_extensao_pedidos_exige_chave(cliente, chave):
    assert cliente.get("/api/extensao/pedidos").status_code == 401
    r = cliente.get("/api/extensao/pedidos", headers={"Authorization": f"Bearer {chave}"}).json()
    assert r["pedidos"] == []
    assert r["intervalo_min"] == 2


def test_coleta_bootcomp_rota(cliente, chave):
    dados = {"eu": "u1", "abertas": ["c1"], "conversas": [{"id": "c1", "contato": "Ana", "mensagens": [
        {"id": "m1", "de_mim": False, "texto": "Remessa CNAB rejeitada"}]}]}
    r = cliente.post("/api/coleta/bootcomp", json=dados, headers={"Authorization": f"Bearer {chave}"}).json()
    assert len(r["novos"]) == 1
    assert r["acompanhar"] == ["c1"]


def test_teste_atendimento(cliente):
    r = cliente.post("/api/teste/atendimento", json={"titulo": "Erro no empenho", "texto": "não estorna"})
    assert r.status_code == 200
    assert r.json()["linha"] == "contabil"


def test_ws_recebe_evento(cliente):
    aid = _criar()
    with cliente.websocket_connect("/ws") as ws:
        cliente.post(f"/api/atendimentos/{aid}/linha", json={"linha": "tesouraria"})
        msg = ws.receive_json()
        assert msg["evento"] == "atendimentos"


def test_teste_atendimento_vai_ao_agente_sem_acao_no_movidesk(cliente):
    r = cliente.post("/api/teste/atendimento", json={"titulo": "Erro no empenho", "texto": "não estorna"}).json()
    db = _db()
    assert db.get(Atendimento, r["id"]).etapa == "trabalhando"
    assert db.query(Pacote).count() == 1
    assert db.query(AcaoMovidesk).count() == 0


def test_ponte_ida_e_volta_pelas_rotas(cliente, chave, monkeypatch):
    import threading

    from central import ponte
    p = ponte.Ponte()
    monkeypatch.setattr(ponte, "movidesk", p)
    resultado = {}
    t = threading.Thread(target=lambda: resultado.update(p.requisitar("GET", "/Ticket/Json?x=1", None, timeout=10)))
    t.start()
    h = {"Authorization": f"Bearer {chave}"}
    pedidos = []
    for _ in range(50):
        pedidos = cliente.get("/api/extensao/pedidos", headers=h).json()["pedidos"]
        if pedidos:
            break
        threading.Event().wait(0.05)
    assert pedidos[0]["caminho"] == "/Ticket/Json?x=1"
    cliente.post("/api/extensao/respostas", headers=h,
                 json={"respostas": [{"id": pedidos[0]["id"], "status": 200, "texto": "{}"}]})
    t.join(5)
    assert resultado == {"status": 200, "texto": "{}"}
    assert p.conectada()
