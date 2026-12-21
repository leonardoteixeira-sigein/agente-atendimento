"""Anexos na conversa: prints, PDFs e textos que o técnico manda para o agente analisar."""
import base64
from pathlib import Path

from central import banco, config, trabalho
from central.modelos import Atendimento, Mensagem, Pacote

PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 64


def _b64(dados: bytes) -> str:
    return base64.b64encode(dados).decode()


def _criar(**k) -> str:
    db = banco.SessionLocal()
    a = Atendimento(origem="movidesk", chave_externa="71636", titulo="Fonte de recurso", linha="contabil",
                    etapa="revisao", rascunho="Olá!", historico=[], **k)
    db.add(a)
    db.commit()
    aid = a.id
    db.close()
    return aid


def _pacote() -> dict:
    db = banco.SessionLocal()
    try:
        return db.query(Pacote).order_by(Pacote.criado_em.desc()).first().conteudo
    finally:
        db.close()


def test_print_fica_guardado_e_vai_ao_agente(cliente):
    aid = _criar()
    r = cliente.post(f"/api/atendimentos/{aid}/mensagem",
                     json={"texto": "Veja o erro", "anexos": [{"nome": "tela.png", "dados": _b64(PNG)}]})
    assert r.status_code == 200
    msg = cliente.get(f"/api/atendimentos/{aid}").json()["mensagens"][0]
    assert msg["anexos"][0]["nome"] == "tela.png"
    assert msg["anexos"][0]["tipo"] == "imagem"
    p = _pacote()
    caminho = Path(p["conversa"][-1]["anexos"][0])
    assert caminho.is_absolute() and caminho.read_bytes() == PNG
    assert Path(p["pasta_anexos"]) == config.carregar().pasta_dados / "anexos" / aid


def test_so_anexo_sem_texto(cliente):
    aid = _criar()
    r = cliente.post(f"/api/atendimentos/{aid}/mensagem",
                     json={"texto": "", "anexos": [{"nome": "nota.pdf", "dados": _b64(b"%PDF-1.4 x")}]})
    assert r.status_code == 200
    assert "anexo" in _pacote()["pedido_do_usuario"].lower()


def test_sem_texto_e_sem_anexo_recusa(cliente):
    aid = _criar()
    assert cliente.post(f"/api/atendimentos/{aid}/mensagem", json={"texto": " "}).status_code == 422


def test_tipo_nao_aceito_recusa_sem_gravar(cliente):
    aid = _criar()
    r = cliente.post(f"/api/atendimentos/{aid}/mensagem",
                     json={"texto": "x", "anexos": [{"nome": "a.png", "dados": _b64(PNG)},
                                                    {"nome": "virus.exe", "dados": _b64(b"MZ")}]})
    assert r.status_code == 422
    assert "virus.exe" in r.json()["detail"]
    assert not (config.carregar().pasta_dados / "anexos" / aid).exists()
    assert banco.SessionLocal().query(Mensagem).count() == 0


def test_arquivo_acima_de_10_mb_recusa(cliente):
    aid = _criar()
    grande = _b64(b"a" * (10 * 1024 * 1024 + 1))
    r = cliente.post(f"/api/atendimentos/{aid}/mensagem",
                     json={"texto": "x", "anexos": [{"nome": "log.txt", "dados": grande}]})
    assert r.status_code == 422
    assert "10 MB" in r.json()["detail"]


def test_mais_de_5_anexos_recusa(cliente):
    aid = _criar()
    itens = [{"nome": f"p{i}.png", "dados": _b64(PNG)} for i in range(6)]
    r = cliente.post(f"/api/atendimentos/{aid}/mensagem", json={"texto": "x", "anexos": itens})
    assert r.status_code == 422


def test_nome_com_pasta_fica_dentro_do_atendimento(cliente):
    aid = _criar()
    cliente.post(f"/api/atendimentos/{aid}/mensagem",
                 json={"texto": "x", "anexos": [{"nome": "..\\..\\fora.png", "dados": _b64(PNG)}]})
    pasta = config.carregar().pasta_dados / "anexos" / aid
    arquivos = list(pasta.iterdir())
    assert len(arquivos) == 1 and arquivos[0].name.endswith("fora.png")
    assert not (config.carregar().pasta_dados / "fora.png").exists()


def test_baixar_anexo_e_bloquear_caminho_de_fora(cliente):
    aid = _criar()
    cliente.post(f"/api/atendimentos/{aid}/mensagem",
                 json={"texto": "x", "anexos": [{"nome": "tela.png", "dados": _b64(PNG)}]})
    arquivo = cliente.get(f"/api/atendimentos/{aid}").json()["mensagens"][0]["anexos"][0]["arquivo"]
    r = cliente.get(f"/api/atendimentos/{aid}/anexos/{arquivo}")
    assert r.status_code == 200 and r.content == PNG
    (config.carregar().pasta_dados / "segredo.txt").write_text("chave")
    assert cliente.get(f"/api/atendimentos/{aid}/anexos/..%2F..%2Fsegredo.txt").status_code == 404


def test_anexo_para_o_agente_de_artefatos(cliente):
    aid = _criar(artefato={"estado": "pergunta", "pedido": {"titulo": "Relatório", "sistema": "contabil",
                                                            "tipo": "relatorio", "entidade": "PM X",
                                                            "requisitos": ["a"], "duvidas": []}})
    r = cliente.post(f"/api/atendimentos/{aid}/mensagem",
                     json={"texto": "O layout é este", "canal": "artefatos",
                           "anexos": [{"nome": "modelo.png", "dados": _b64(PNG)}]})
    assert r.status_code == 200
    p = _pacote()
    assert p["tipo"] == "artefato"
    assert Path(p["anexos"][0]).read_bytes() == PNG
    assert p["pasta_anexos"]


def test_conversa_que_muda_a_resposta_marca_a_mensagem(db):
    a = Atendimento(origem="movidesk", chave_externa="1", titulo="t", linha="contabil", etapa="revisao",
                    rascunho="Olá! antigo", historico=[])
    db.add(a)
    db.commit()
    trabalho.pedir(db, a, "conversa", "Deixe mais curto")
    pid = trabalho.pegar(db)["pacote_id"]
    trabalho.receber_resultado(db, {"pacote_id": pid, "resultado": {"resposta": "Encurtei.",
                                                                    "resposta_cliente": "Olá! novo"}})
    m = db.query(Mensagem).filter_by(atendimento_id=a.id).one()
    assert m.alterou_resposta is True


def test_detalhe_mostra_a_marca(cliente):
    aid = _criar()
    db = banco.SessionLocal()
    db.add(Mensagem(atendimento_id=aid, autor="agente", texto="Encurtei.", alterou_resposta=True))
    db.commit()
    db.close()
    assert cliente.get(f"/api/atendimentos/{aid}").json()["mensagens"][0]["alterou_resposta"] is True


def test_falha_na_conversa_aparece_na_conversa(db):
    a = Atendimento(origem="movidesk", chave_externa="2", titulo="t", linha="contabil", etapa="revisao",
                    rascunho="Olá!", historico=[], diagnostico="Diagnóstico bom")
    db.add(a)
    db.commit()
    trabalho.pedir(db, a, "conversa", "Gere a resposta")
    pid = trabalho.pegar(db)["pacote_id"]
    trabalho.receber_resultado(db, {"pacote_id": pid, "erro": "O Claude passou de 10 minutos sem terminar."})
    m = db.query(Mensagem).filter_by(atendimento_id=a.id).one()
    assert m.autor == "agente" and "10 minutos" in m.texto
    db.refresh(a)
    assert a.diagnostico == "Diagnóstico bom"
