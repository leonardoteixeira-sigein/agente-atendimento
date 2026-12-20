from pathlib import Path

from central import agentes, config, trabalho
from central.modelos import AcaoMovidesk, Atendimento, Caso, Mensagem, Pacote

RESULTADO_OK = {"diagnostico": "Bloqueio separado da reserva.", "resposta_cliente": "Olá!\n\n1. Faça X.",
                "confianca": "alta", "fontes": [{"tipo": "central_ajuda", "ref": "contabil/03"}],
                "perguntas_para_voce": [], "licao_sugerida": None,
                "pedido_artefato": None}


def _atendimento(db, titulo="Saldo bloqueado após anular reserva de dotação", linha="contabil", **k):
    a = Atendimento(origem="movidesk", chave_externa=k.pop("chave", "1"), titulo=titulo, linha=linha,
                    fila="Contábil - Fila de atendimento",
                    historico=[{"id": "1", "data": "", "autor": "Ana", "tipo": "cliente",
                                "texto": "Anulei a reserva mas o saldo da dotação continua bloqueado."}], **k)
    db.add(a)
    db.commit()
    return a


def test_regras_em_todo_agente():
    regras = (Path(agentes.PASTA) / "_regras.md").read_text(encoding="utf-8").strip()
    for linha in ("contabil", "tesouraria", "planejamento", "prestacao"):
        p = agentes.perfil(linha)
        assert p["instrucoes"].strip().endswith(regras)
        assert p["habilidades"]
        assert p["nome"].startswith("Agente")


def test_contrato_valida():
    assert agentes.validar("novo", RESULTADO_OK) == []
    assert agentes.validar("ajuste", RESULTADO_OK) == []
    erros = agentes.validar("novo", {k: v for k, v in RESULTADO_OK.items() if k != "resposta_cliente"})
    assert erros and "resposta_cliente" in erros[0]
    assert agentes.validar("conversa", {"resposta": "ok", "resposta_cliente": None}) == []


def test_despacho_base_alta_sem_pacote(db):
    texto = "Saldo bloqueado após anular reserva de dotação\nAnulei a reserva mas o saldo da dotação continua bloqueado."
    db.add(Caso(linha="contabil", problema=texto, solucao="Desbloqueie em Execução › Bloqueios.", confianca=0.8))
    db.commit()
    a = _atendimento(db)
    assert trabalho.despachar(db, a, config.carregar()) == "base"
    db.refresh(a)
    assert a.etapa == "revisao"
    assert "Bloqueios" in a.rascunho
    assert a.caso_usado_id
    assert db.query(Pacote).count() == 0
    assert db.query(AcaoMovidesk).count() == 1  # macro de atribuir (fila do time)


def test_despacho_agente_cria_pacote_com_trechos(db):
    a = _atendimento(db)
    assert trabalho.despachar(db, a, config.carregar()) == "agente"
    db.refresh(a)
    assert a.etapa == "trabalhando"
    p = db.query(Pacote).one()
    c = p.conteudo
    assert c["agente"]["linha"] == "contabil"
    assert c["trechos_central_ajuda"]
    assert c["contrato"] == agentes.contrato("novo")
    assert c["atendimento"]["numero"] == "1"


def test_prestacao_ignorada_sem_forcar(db):
    a = _atendimento(db, titulo="e-Sfinge recusa", linha="prestacao")
    assert trabalho.despachar(db, a, config.carregar()) == "ignorado"
    assert db.query(Pacote).count() == 0


def test_forcar_gera(db):
    a = _atendimento(db, titulo="e-Sfinge recusa", linha="prestacao")
    assert trabalho.despachar(db, a, config.carregar(), forcar=True) == "agente"


def test_resultado_vai_para_revisao(db):
    a = _atendimento(db)
    trabalho.despachar(db, a, config.carregar())
    pacote = trabalho.pegar(db)
    assert pacote["pacote_id"]
    trabalho.receber_resultado(db, {"pacote_id": pacote["pacote_id"], "resultado": RESULTADO_OK, "sessao": "s1"})
    db.refresh(a)
    assert a.etapa == "revisao"
    assert a.rascunho.startswith("Olá!")
    assert a.sessao_claude == "s1"
    assert a.confianca == "alta"
    assert trabalho.pegar(db) is None


def test_resultado_fora_do_contrato_recusado(db):
    a = _atendimento(db)
    trabalho.despachar(db, a, config.carregar())
    pid = trabalho.pegar(db)["pacote_id"]
    ruim = {k: v for k, v in RESULTADO_OK.items() if k != "resposta_cliente"}
    try:
        trabalho.receber_resultado(db, {"pacote_id": pid, "resultado": ruim})
        assert False, "deveria recusar"
    except trabalho.ResultadoInvalido as e:
        assert "resposta_cliente" in str(e)
    db.refresh(a)
    assert a.etapa == "trabalhando"


def test_limite_pausa_motor(db):
    a = _atendimento(db)
    trabalho.despachar(db, a, config.carregar())
    pid = trabalho.pegar(db)["pacote_id"]
    trabalho.receber_resultado(db, {"pacote_id": pid, "erro": "limite"})
    assert db.get(Pacote, pid).estado == "pendente"
    assert trabalho.pegar(db) is None
    assert trabalho.estado_motor(db)["pausado_ate"]
    texto = "Retorno CNAB não baixa pagamento\nO retorno do CNAB não baixou o pagamento."
    db.add(Caso(linha="tesouraria", problema=texto, solucao="Confira o convênio.", confianca=0.9))
    db.commit()
    b = Atendimento(origem="bootcomp", chave_externa="c9", titulo="Retorno CNAB não baixa pagamento",
                    linha="tesouraria", historico=[{"tipo": "cliente", "texto": "O retorno do CNAB não baixou o pagamento."}])
    db.add(b)
    db.commit()
    assert trabalho.despachar(db, b, config.carregar()) == "base"


def test_erro_do_agente_vai_para_revisao(db):
    a = _atendimento(db)
    trabalho.despachar(db, a, config.carregar())
    pid = trabalho.pegar(db)["pacote_id"]
    trabalho.receber_resultado(db, {"pacote_id": pid, "erro": "O Claude não respondeu em JSON."})
    db.refresh(a)
    assert a.etapa == "revisao"
    assert "Não consegui preparar" in a.diagnostico


def test_conversa_vira_mensagem(db):
    a = _atendimento(db, etapa="revisao", rascunho="Olá! antigo")
    trabalho.pedir(db, a, "conversa", "O cliente usa bloqueio por fonte?")
    pid = trabalho.pegar(db)["pacote_id"]
    trabalho.receber_resultado(db, {"pacote_id": pid, "resultado": {"resposta": "Não dá para saber.",
                                                                    "resposta_cliente": None}})
    msgs = db.query(Mensagem).filter_by(atendimento_id=a.id).all()
    assert [m.autor for m in msgs] == ["agente"]
    db.refresh(a)
    assert a.rascunho == "Olá! antigo"


def test_rota_sem_chave_401(cliente):
    assert cliente.get("/api/agente/trabalho").status_code == 401


def test_rota_com_chave(cliente, chave):
    r = cliente.get("/api/agente/trabalho", headers={"Authorization": f"Bearer {chave}"})
    assert r.status_code == 200
    assert r.json() == {"pacote": None}
