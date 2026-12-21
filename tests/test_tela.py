def test_tela_e_arquivos_pedem_conferencia_de_versao(cliente):
    """Depois de uma atualização da Central, o navegador não pode continuar com o app.js antigo."""
    for caminho in ("/", "/static/app.js", "/static/estilo.css"):
        r = cliente.get(caminho)
        assert r.status_code == 200, caminho
        assert "no-cache" in r.headers.get("cache-control", ""), caminho
