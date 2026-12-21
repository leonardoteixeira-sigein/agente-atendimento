from central import casos, central_ajuda
from central.modelos import Atendimento, Caso


def _atendimento(db, titulo, texto_cliente, linha="contabil", chave="1"):
    a = Atendimento(origem="movidesk", chave_externa=chave, titulo=titulo, linha=linha,
                    historico=[{"id": "1", "data": "", "autor": "Maria", "tipo": "cliente", "texto": texto_cliente}])
    db.add(a)
    db.commit()
    return a


def test_trechos_carregam():
    ts = central_ajuda.trechos()
    assert len(ts) > 50
    assert any("tesouraria" in t["linhas"] for t in ts)


def test_trechos_nao_perdem_texto():
    """Seção longa vira partes (nenhum texto cortado) e o índice não entra na busca."""
    ts = central_ajuda.trechos()
    assert all(len(t["texto"]) <= 4000 for t in ts)
    assert not any(t["origem"] == central_ajuda.INDICE for t in ts)
    corpo = "\n\n".join(f"parágrafo {i} " + "x" * 300 for i in range(20))
    partes = central_ajuda._partes(corpo)
    assert len(partes) > 1 and all(len(p) <= central_ajuda.TAMANHO_TRECHO for p in partes)
    assert "\n\n".join(partes) == corpo


def test_indice_em_dia():
    """INDICE.md bate com a base: depois de mexer em central/conhecimento, rode python -m central.indice_conhecimento."""
    from central import indice_conhecimento
    assert (central_ajuda.PASTA / central_ajuda.INDICE).read_text(encoding="utf-8") == indice_conhecimento.gerar()


def test_buscar_trecho_cnab():
    achados = central_ajuda.buscar_trechos("remessa CNAB240 rejeitada", "tesouraria")
    assert achados
    assert "tesouraria" in achados[0]["origem"]


def test_aprender_cria_caso_sem_dados_pessoais(db):
    a = _atendimento(db, "Saldo bloqueado", "Meu CPF 123.456.789-09, saldo bloqueado após anular reserva")
    caso = casos.aprender(db, a, "Olá!\n\nDesbloqueie em Execução > Bloqueios e desbloqueios.\n\nAtenciosamente,\nLeo", [])
    assert caso.id
    assert "123.456" not in caso.problema
    assert "Bloqueios e desbloqueios" in caso.solucao
    assert "Atenciosamente" not in caso.solucao
    assert caso.origem == "enviado"


def test_caso_alta_apos_aprovacoes(db):
    problema = "Saldo continua bloqueado na dotação após anular a reserva de dotação"
    resposta = "Desbloqueie em Execução > Bloqueios e desbloqueios de dotação."
    a = _atendimento(db, "Bloqueio de dotação", problema)
    caso = casos.aprender(db, a, resposta, [])
    for n in (2, 3):
        b = _atendimento(db, "Bloqueio de dotação", problema, chave=str(n))
        b.caso_usado_id, b.rascunho = caso.id, resposta
        casos.aprender(db, b, resposta, [])
    db.refresh(caso)
    assert round(caso.confianca, 2) == 0.7
    achado = casos.buscar_casos(db, "Bloqueio de dotação " + problema, "contabil")[0]
    assert achado["id"] == caso.id
    assert achado["nivel"] == "alta"


def test_correcao_baixa_confianca(db):
    usado = Caso(linha="contabil", problema="saldo bloqueado reserva", solucao="Faça X.", confianca=0.7)
    db.add(usado)
    db.commit()
    a = _atendimento(db, "Saldo bloqueado", "saldo bloqueado reserva")
    a.caso_usado_id, a.rascunho = usado.id, "Faça X."
    novo = casos.aprender(db, a, "Na verdade é preciso desbloquear a dotação em outra tela, passo a passo diferente.", [])
    db.refresh(usado)
    assert round(usado.confianca, 2) == 0.55
    assert usado.correcoes == 1
    assert novo.id != usado.id
    assert novo.origem == "correcao"


def test_outra_linha_nao_aparece(db):
    db.add(Caso(linha="tesouraria", problema="retorno cnab nao baixa pagamento", solucao="x", confianca=0.9))
    db.commit()
    assert casos.buscar_casos(db, "retorno cnab nao baixa pagamento", "contabil") == []


def test_rascunho_do_caso(db):
    c = Caso(linha="contabil", problema="p", solucao="Passo 1.", confianca=0.9)
    texto = casos.rascunho_do_caso(c, None)
    assert texto.startswith("Olá!")
    assert "Passo 1." in texto
