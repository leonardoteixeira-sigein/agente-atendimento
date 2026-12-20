"""Agente de artefatos pela Central: pedido sugerido pelo agente da linha, fila própria, perguntas e retomada."""
from central import agentes, trabalho
from central.modelos import Atendimento, Mensagem, Pacote

from .test_trabalho import RESULTADO_OK, _atendimento

PEDIDO = {"sistema": "contabil", "entidade": "Prefeitura de Itatiaia", "tipo": "relatorio",
          "titulo": "Relação de restos a pagar com processo",
          "requisitos": ["Coluna com número e ano do processo", "Agrupar por exercício"],
          "duvidas": ["Os campos adicionais são os do processo administrativo?"]}

ART_PERGUNTA = {"situacao": "pergunta", "mensagem": "Preciso confirmar a origem do processo.",
                "perguntas": ["O processo vem do campo adicional ou do processo administrativo?"],
                "branch": "demanda/2026-12-20-itatiaia-restos", "pr_url": "", "artefatos": [], "conferencia": ""}

ART_CONCLUIDO = {"situacao": "concluido", "mensagem": "Relatório criado e conferido.", "perguntas": [],
                 "branch": "demanda/2026-12-20-itatiaia-restos",
                 "pr_url": "https://github.com/sigeinbr/artefatos-betha/pull/30",
                 "artefatos": [{"nome": "[AGENTE] Relação de restos a pagar", "link": "https://studio/relatorio/9"}],
                 "conferencia": "Aprovado: 3 requisitos atendidos."}


def _com_rascunho(db, pedido=PEDIDO):
    a = _atendimento(db, titulo="Relação de Resto a Pagar", chave="70815", solicitante="Eliel Souza")
    p = trabalho.pedir(db, a, "novo")
    trabalho.pegar(db)
    trabalho.receber_resultado(db, {"pacote_id": p.id, "resultado": {**RESULTADO_OK, "pedido_artefato": pedido},
                                    "sessao": "s-linha"})
    db.refresh(a)
    return a


def test_contratos():
    assert agentes.validar("novo", {**RESULTADO_OK, "pedido_artefato": PEDIDO}) == []
    assert agentes.validar("novo", {**RESULTADO_OK, "pedido_artefato": None}) == []
    assert agentes.validar("artefato", ART_PERGUNTA) == []
    assert agentes.validar("artefato", ART_CONCLUIDO) == []
    assert agentes.validar("artefato", {**ART_PERGUNTA, "situacao": "talvez"})


def test_agente_da_linha_sugere_o_pedido(db):
    a = _com_rascunho(db)
    assert a.artefato["estado"] == "sugerido"
    assert a.artefato["pedido"]["titulo"] == PEDIDO["titulo"]


def test_sem_pedido_nao_cria_artefato(db):
    a = _com_rascunho(db, pedido=None)
    assert not a.artefato


def test_pedido_sugerido_passa_pela_lgpd(db):
    a = _com_rascunho(db, pedido={**PEDIDO, "requisitos": ["Enviar para Eliel Souza o CPF 123.456.789-09"]})
    texto = " ".join(a.artefato["pedido"]["requisitos"])
    assert "123.456.789-09" not in texto and "Eliel" not in texto


def test_enviar_cria_pacote_na_fila_propria(db):
    a = _com_rascunho(db)
    p = trabalho.pedir_artefato(db, a)
    assert p.tipo == "artefato" and a.artefato["estado"] == "na_fila"
    assert trabalho.pegar(db) is None  # a fila dos rascunhos não entrega artefato
    pacote = trabalho.pegar(db, fila="artefatos")
    assert pacote["pacote_id"] == p.id and pacote["pedido"]["titulo"] == PEDIDO["titulo"]
    assert pacote["ticket"]["numero"] == "70815"
    assert pacote["contrato"] == agentes.contrato("artefato")
    assert pacote["sessao"] == ""  # sessão própria, não a do agente da linha
    db.refresh(a)
    assert a.artefato["estado"] == "trabalhando"


def test_pergunta_vai_para_a_conversa_e_resposta_retoma_a_sessao(db):
    a = _com_rascunho(db)
    p = trabalho.pedir_artefato(db, a)
    trabalho.pegar(db, fila="artefatos")
    trabalho.receber_resultado(db, {"pacote_id": p.id, "resultado": ART_PERGUNTA, "sessao": "s-art"})
    db.refresh(a)
    assert a.artefato["estado"] == "pergunta" and a.artefato["sessao"] == "s-art"
    msgs = db.query(Mensagem).filter_by(atendimento_id=a.id, canal="artefatos").all()
    assert msgs[-1].autor == "artefatos" and "campo adicional" in msgs[-1].texto

    p2 = trabalho.pedir_artefato(db, a, "Use o campo adicional Número Processo.")
    pacote = trabalho.pegar(db, fila="artefatos")
    assert pacote["pacote_id"] == p2.id and pacote["sessao"] == "s-art"
    assert pacote["mensagem_do_tecnico"] == "Use o campo adicional Número Processo."
    assert db.query(Mensagem).filter_by(atendimento_id=a.id, canal="artefatos", autor="voce").count() == 1


def test_concluido_guarda_branch_pr_e_artefatos(db):
    a = _com_rascunho(db)
    p = trabalho.pedir_artefato(db, a)
    trabalho.pegar(db, fila="artefatos")
    trabalho.receber_resultado(db, {"pacote_id": p.id, "resultado": ART_CONCLUIDO, "sessao": "s-art"})
    db.refresh(a)
    art = a.artefato
    assert art["estado"] == "concluido" and art["pr_url"].endswith("/pull/30")
    assert art["artefatos"][0]["nome"].startswith("[AGENTE]") and "Aprovado" in art["conferencia"]


def test_erro_do_agente_de_artefatos(db):
    a = _com_rascunho(db)
    p = trabalho.pedir_artefato(db, a)
    trabalho.pegar(db, fila="artefatos")
    trabalho.receber_resultado(db, {"pacote_id": p.id, "erro": "O Chrome da Central não abriu."})
    db.refresh(a)
    assert a.artefato["estado"] == "erro" and "Chrome" in a.artefato["mensagem"]
    assert a.etapa == "revisao"  # o rascunho do agente da linha não é apagado


def test_limite_devolve_o_artefato_para_a_fila(db):
    a = _com_rascunho(db)
    p = trabalho.pedir_artefato(db, a)
    trabalho.pegar(db, fila="artefatos")
    trabalho.receber_resultado(db, {"pacote_id": p.id, "erro": "limite"})
    db.refresh(a)
    assert db.get(Pacote, p.id).estado == "pendente" and a.artefato["estado"] == "na_fila"


def test_rotas(cliente, chave, db):
    client = cliente
    a = _com_rascunho(db)
    det = client.get(f"/api/atendimentos/{a.id}").json()
    assert det["artefato"]["estado"] == "sugerido"
    editado = {**PEDIDO, "titulo": "Restos a pagar por exercício"}
    r = client.post(f"/api/atendimentos/{a.id}/artefato", json={"pedido": editado})
    assert r.status_code == 200
    assert client.post(f"/api/atendimentos/{a.id}/artefato", json={"mensagem": "e aí?"}).status_code == 409
    pacote = client.get("/api/agente/trabalho?fila=artefatos",
                        headers={"Authorization": f"Bearer {chave}"}).json()["pacote"]
    assert pacote["pedido"]["titulo"] == "Restos a pagar por exercício"
    client.post("/api/agente/resultado", headers={"Authorization": f"Bearer {chave}"},
                json={"pacote_id": pacote["pacote_id"], "resultado": ART_PERGUNTA, "sessao": "s-art"})
    r = client.post(f"/api/atendimentos/{a.id}/mensagem", json={"texto": "Campo adicional.", "canal": "artefatos"})
    assert r.status_code == 200
    det = client.get(f"/api/atendimentos/{a.id}").json()
    assert det["artefato"]["estado"] == "na_fila"
    canais = [(m["canal"], m["autor"]) for m in det["mensagens"]]
    assert ("artefatos", "artefatos") in canais and ("artefatos", "voce") in canais


def test_rota_sem_pedido_recusa(cliente, db):
    client = cliente
    a = _atendimento(db, chave="71000")
    assert client.post(f"/api/atendimentos/{a.id}/artefato", json={}).status_code == 422


def test_pedido_manual_sem_sugestao(cliente, db):
    client = cliente
    a = _atendimento(db, chave="71001")
    r = client.post(f"/api/atendimentos/{a.id}/artefato", json={"pedido": PEDIDO})
    assert r.status_code == 200
    db.expire_all()
    assert db.get(Atendimento, a.id).artefato["estado"] == "na_fila"


def test_banco_antigo_mensagens_ficam_no_canal_da_linha(tmp_path):
    import sqlite3

    from central import banco
    arq = tmp_path / "velho.db"
    with sqlite3.connect(arq) as c:
        c.execute("CREATE TABLE mensagens (id INTEGER PRIMARY KEY, atendimento_id VARCHAR(12), autor VARCHAR(10), "
                  "texto TEXT, criado_em DATETIME)")
        c.execute("INSERT INTO mensagens (atendimento_id, autor, texto) VALUES ('a1', 'voce', 'pergunta antiga')")
    banco.usar_banco(f"sqlite:///{arq.as_posix()}")
    banco.criar_tabelas()
    with sqlite3.connect(arq) as c:
        assert c.execute("SELECT canal FROM mensagens").fetchall() == [("linha",)]
        assert "artefato" in {r[1] for r in c.execute("PRAGMA table_info(atendimentos)")}
