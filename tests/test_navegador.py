"""Navegador da Central: as ferramentas que o agente de artefatos usa no lugar do Claude in Chrome.

Roda contra um Chrome de verdade, sem janela, com perfil temporário e porta própria (não toca no Chrome do usuário).
"""
import asyncio
import json
import socket
from pathlib import Path

import pytest

from navegador import chrome
from navegador.ferramentas import Navegador

pytestmark = [pytest.mark.timeout(120),
              pytest.mark.skipif(not chrome.caminho_chrome(), reason="Chrome não instalado")]

PAGINA = """<!doctype html><html><head><title>Studio de teste</title></head><body>
<header>CUSTOM INFORMATICA LTDA</header>
<main><h1>Scripts</h1>
<input id="busca" placeholder="Pesquisar">
<button id="novo" onclick="document.getElementById('saida').textContent='criado:'+document.getElementById('busca').value">+SCRIPT</button>
<a href="/script/42">[AGENTE] Fonte - Restos</a>
<p id="saida"></p>
<input type="file" id="arquivo" onchange="document.getElementById('saida').textContent='arquivo:'+this.files[0].name">
<div class="CodeMirror">x</div>
</main></body></html>"""


def _porta_livre() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture(scope="module")
def ambiente(tmp_path_factory):
    pasta = tmp_path_factory.mktemp("nav")
    (pasta / "studio.html").write_text(PAGINA, encoding="utf-8")
    porta = _porta_livre()
    proc = chrome.abrir(pasta / "perfil", porta, sem_janela=True)
    yield {"pasta": pasta, "porta": porta, "url": (pasta / "studio.html").as_uri()}
    proc.kill()


def _rodar(ambiente, passos):
    async def principal():
        nav = Navegador(porta=ambiente["porta"], downloads=ambiente["pasta"])
        try:
            return await passos(nav)
        finally:
            await nav.fechar()
    return asyncio.run(principal())


def test_abre_e_le_o_texto(ambiente):
    async def passos(nav):
        await nav.navigate(ambiente["url"])
        return await nav.get_page_text()
    texto = _rodar(ambiente, passos)
    assert "Scripts" in texto and "+SCRIPT" in texto


def test_javascript_devolve_a_ultima_expressao_com_await(ambiente):
    async def passos(nav):
        await nav.navigate(ambiente["url"])
        return await nav.javascript_tool(
            "const x = await Promise.resolve(2); [...document.querySelectorAll('a[href*=\"/script/\"]')].map(a => a.getAttribute('href')).concat([x])")
    assert json.loads(_rodar(ambiente, passos)) == ["/script/42", 2]


def test_erro_de_javascript_vira_mensagem(ambiente):
    async def passos(nav):
        await nav.navigate(ambiente["url"])
        return await nav.javascript_tool("naoExiste.valor")
    assert "naoExiste" in _rodar(ambiente, passos)


def test_find_da_ref_e_clique_e_digitacao_funcionam(ambiente):
    async def passos(nav):
        await nav.navigate(ambiente["url"])
        achados = await nav.find("Pesquisar")
        ref = achados.split("[")[1].split("]")[0]
        await nav.computer("left_click", ref=ref)
        await nav.computer("type", text="restos")
        botao = (await nav.find("+SCRIPT")).split("[")[1].split("]")[0]
        await nav.computer("left_click", ref=botao)
        return await nav.javascript_tool("document.getElementById('saida').textContent")
    assert json.loads(_rodar(ambiente, passos)) == "criado:restos"


def test_tecla_com_modificador(ambiente):
    async def passos(nav):
        await nav.navigate(ambiente["url"])
        ref = (await nav.find("Pesquisar")).split("[")[1].split("]")[0]
        await nav.computer("left_click", ref=ref)
        await nav.computer("type", text="abc")
        await nav.computer("key", text="ctrl+a BackSpace")
        return await nav.javascript_tool("document.getElementById('busca').value")
    assert json.loads(_rodar(ambiente, passos)) == ""


def test_read_page_lista_interativos_com_ref(ambiente):
    async def passos(nav):
        await nav.navigate(ambiente["url"])
        return await nav.read_page(filtro="interactive")
    arvore = _rodar(ambiente, passos)
    assert "button" in arvore and "+SCRIPT" in arvore and "[ref_" in arvore and "/script/42" in arvore


def test_captura_de_tela_devolve_png(ambiente):
    async def passos(nav):
        await nav.navigate(ambiente["url"])
        return await nav.computer("screenshot")
    img = _rodar(ambiente, passos)
    assert img.data[:4] == b"\x89PNG"


def test_lote_para_no_primeiro_erro(ambiente):
    async def passos(nav):
        return await nav.browser_batch([
            {"name": "navigate", "input": {"url": ambiente["url"]}},
            {"name": "computer", "input": {"action": "left_click", "ref": "ref_9999"}},
            {"name": "get_page_text", "input": {}},
        ])
    saidas = _rodar(ambiente, passos)
    textos = [s for s in saidas if isinstance(s, str)]
    assert any("ref_9999" in t for t in textos)
    assert not any("+SCRIPT" in t for t in textos)


def test_envio_de_arquivo(ambiente):
    arq = ambiente["pasta"] / "relatorio.jrxml"
    arq.write_text("<jasperReport/>", encoding="utf-8")

    async def passos(nav):
        await nav.navigate(ambiente["url"])
        ref = await nav.javascript_tool("1")  # garante a página pronta
        achados = await nav.read_page(filtro="interactive")
        ref = [linha for linha in achados.splitlines() if "file" in linha][0].split("[")[1].split("]")[0]
        await nav.file_upload([str(arq)], ref)
        return await nav.javascript_tool("document.getElementById('saida').textContent")
    assert json.loads(_rodar(ambiente, passos)) == "arquivo:relatorio.jrxml"


def test_cada_navegador_tem_a_propria_aba(ambiente):
    async def passos(nav):
        await nav.navigate(ambiente["url"])
        return await nav.tabs_context_mcp()
    ctx1 = _rodar(ambiente, passos)
    ctx2 = _rodar(ambiente, passos)
    assert json.loads(ctx1)["tabId"] != json.loads(ctx2)["tabId"]


def test_abrir_reaproveita_chrome_ja_aberto(ambiente):
    assert chrome.esta_aberto(ambiente["porta"])
    assert chrome.garantir(Path(ambiente["pasta"]) / "perfil", ambiente["porta"]) is None


def test_servidor_mcp_lista_e_executa_ferramentas(ambiente):
    import sys

    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    raiz = Path(__file__).resolve().parent.parent
    params = StdioServerParameters(command=sys.executable, args=["-m", "navegador.servidor"], cwd=str(raiz),
                                   env={**__import__("os").environ, "CENTRAL_NAVEGADOR_PORTA": str(ambiente["porta"])})

    async def principal():
        async with stdio_client(params) as (ler, escrever):
            async with ClientSession(ler, escrever) as s:
                await s.initialize()
                nomes = {t.name for t in (await s.list_tools()).tools}
                await s.call_tool("navigate", {"url": ambiente["url"]})
                texto = await s.call_tool("get_page_text", {})
                foto = await s.call_tool("computer", {"action": "screenshot"})
                return nomes, texto.content[0].text, foto.content[0].type
    nomes, texto, tipo_foto = asyncio.run(principal())
    assert {"navigate", "get_page_text", "javascript_tool", "find", "read_page", "computer", "browser_batch",
            "file_upload", "tabs_context_mcp"} <= nomes
    assert "+SCRIPT" in texto
    assert tipo_foto == "image"
