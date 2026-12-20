from central import lgpd, texto, triagem


def test_anonimiza_cpf_email():
    s = lgpd.anonimizar("CPF 123.456.789-09 e joao@x.com")
    assert "123.456" not in s
    assert "joao@" not in s


def test_mantem_conta_pcasp():
    assert "1.1.1.1.1.01.00" in lgpd.anonimizar("conta 1.1.1.1.1.01.00")


def test_linha_contabil():
    assert triagem.linha_de("Erro ao estornar empenho", "", "liquidação parcial", "") == "contabil"


def test_linha_tesouraria():
    assert triagem.linha_de("Retorno CNAB240 não baixa", "", "", "") == "tesouraria"


def test_linha_planejamento():
    assert triagem.linha_de("Como copiar as peças da LOA", "", "", "") == "planejamento"


def test_linha_prestacao():
    assert triagem.linha_de("e-Sfinge recusando", "", "", "") == "prestacao"


def test_sem_linha():
    assert triagem.linha_de("Bom dia", "", "preciso de ajuda", "") == "sem_linha"


def test_categoria_pesa():
    assert triagem.linha_de("Dúvida", "Tesouraria", "", "") == "tesouraria"


def test_sinonimo():
    assert set(texto.tokens("RP")) <= set(texto.tokens("restos a pagar"))


def test_dificuldade_faixa():
    assert triagem.dificuldade("Dúvida", "", "como faço") == 1
    assert 3 <= triagem.dificuldade("Erro na implantação", "", "") <= 5


def test_empate_decidido_pelo_titulo():
    assert triagem.linha_de("e-Sfinge recusa remessa de dezembro", "", "A remessa volta com erro de natureza.",
                            "") == "prestacao"
