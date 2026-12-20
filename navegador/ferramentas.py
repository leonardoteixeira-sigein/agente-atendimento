"""As ferramentas do navegador da Central, com os mesmos nomes e o mesmo sentido das do Claude in Chrome que as skills
do artefatos-betha usam (navigate, get_page_text, javascript_tool, find, read_page, computer, browser_batch,
file_upload, tabs_context_mcp). Cada instância trabalha numa aba própria do Chrome da Central."""
from __future__ import annotations

import asyncio
import base64
import json
from pathlib import Path

from playwright.async_api import async_playwright

from . import chrome

LIMITE_TEXTO = 50000

# marca elementos com data-central-ref e descreve cada um numa linha "papel "nome" [ref_N]"
_JS_DESCREVER = r"""
(args) => {
  const [consulta, soInterativos, limite] = args;
  const INTER = 'a,button,input,select,textarea,summary,[role=button],[role=link],[role=tab],[role=menuitem],' +
                '[role=checkbox],[role=option],[onclick],[contenteditable=true],[tabindex]:not([tabindex="-1"])';
  window.__centralRef = window.__centralRef || 0;
  const visivel = (el) => { const r = el.getBoundingClientRect(); const s = getComputedStyle(el);
    return (r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none') || el.type === 'file'; };
  const papel = (el) => el.getAttribute('role') || (el.tagName === 'A' ? 'link' : el.tagName === 'INPUT' ?
    (el.type === 'file' ? 'file' : el.type === 'checkbox' ? 'checkbox' : 'textbox') : el.tagName.toLowerCase());
  const nome = (el) => (el.getAttribute('aria-label') || el.getAttribute('placeholder') || el.getAttribute('title') ||
    (el.tagName === 'INPUT' || el.tagName === 'TEXTAREA' ? (el.value || el.name || '') : el.innerText || el.textContent || '')
    ).replace(/\s+/g, ' ').trim().slice(0, 120);
  const ref = (el) => { if (!el.dataset.centralRef) el.dataset.centralRef = 'ref_' + (++window.__centralRef); return el.dataset.centralRef; };
  let elementos = [...document.querySelectorAll(soInterativos ? INTER : INTER + ',h1,h2,h3,h4,label,td,th,li,p,span,div')];
  const linhas = [];
  for (const el of elementos) {
    if (!visivel(el)) continue;
    const n = nome(el);
    if (!soInterativos && !el.matches(INTER) && (!n || el.children.length > 0)) continue;
    const href = el.tagName === 'A' ? ' href="' + (el.getAttribute('href') || '') + '"' : '';
    const linha = papel(el) + ' "' + n + '"' + href;
    if (consulta && !linha.toLowerCase().includes(consulta.toLowerCase())) continue;
    linhas.push(linha + ' [' + ref(el) + ']');
    if (linhas.length >= limite) break;
  }
  return linhas.join('\n');
}
"""

_JS_TEXTO = r"""
() => { const a = document.querySelector('article') || document.querySelector('main');
  return ((a && a.innerText.trim()) ? a.innerText : document.body ? document.body.innerText : '') || ''; }
"""

_TECLAS = {"return": "Enter", "enter": "Enter", "tab": "Tab", "escape": "Escape", "esc": "Escape",
           "backspace": "Backspace", "delete": "Delete", "space": "Space", "up": "ArrowUp", "down": "ArrowDown",
           "left": "ArrowLeft", "right": "ArrowRight", "page_up": "PageUp", "page_down": "PageDown",
           "pageup": "PageUp", "pagedown": "PageDown", "home": "Home", "end": "End",
           "ctrl": "Control", "control": "Control", "cmd": "Control", "meta": "Meta", "super": "Meta",
           "win": "Meta", "windows": "Meta", "alt": "Alt", "shift": "Shift"}


def _tecla(combo: str) -> str:
    partes = []
    for p in combo.split("+"):
        k = _TECLAS.get(p.strip().lower(), p.strip())
        if len(k) > 1 and k[0].islower() and k not in ("a",):
            k = k[0].upper() + k[1:]
        partes.append(k)
    return "+".join(partes)


def _modificadores(texto: str | None) -> list[str]:
    return [_TECLAS.get(m.strip().lower(), m.strip()) for m in (texto or "").split("+") if m.strip()]


class Navegador:
    def __init__(self, porta: int = chrome.PORTA_PADRAO, downloads: Path | None = None, perfil: Path | None = None):
        self.porta = porta
        self.perfil = perfil or chrome.PERFIL_PADRAO
        self.downloads = Path(downloads or Path.home() / "Downloads")
        self._pw = self._browser = self._page = self._cdp = None

    async def _pagina(self):
        if self._page is not None and not self._page.is_closed():
            return self._page
        if self._browser is None:
            chrome.garantir(self.perfil, self.porta)
            self._pw = await async_playwright().start()
            self._browser = await self._pw.chromium.connect_over_cdp(f"http://127.0.0.1:{self.porta}")
            try:
                sessao = await self._browser.new_browser_cdp_session()
                await sessao.send("Browser.setDownloadBehavior",
                                  {"behavior": "allow", "downloadPath": str(self.downloads)})
            except Exception:  # noqa: BLE001  (sem download automático: o agente avisa)
                pass
        contexto = self._browser.contexts[0] if self._browser.contexts else await self._browser.new_context()
        self._page = await contexto.new_page()
        self._cdp = await contexto.new_cdp_session(self._page)
        return self._page

    async def fechar(self, fechar_aba: bool = True) -> None:
        try:
            if fechar_aba and self._page is not None and not self._page.is_closed():
                await self._page.close()
        finally:
            if self._pw is not None:
                await self._pw.stop()  # desconecta; o Chrome da Central continua aberto
            self._pw = self._browser = self._page = self._cdp = None

    # ---------- ferramentas ----------

    async def tabs_context_mcp(self, createIfEmpty: bool = True) -> str:  # noqa: N803  (nome igual ao do Chrome)
        page = await self._pagina()
        alvo = await self._cdp.send("Target.getTargetInfo")
        return json.dumps({"tabId": alvo["targetInfo"]["targetId"], "url": page.url, "title": await page.title()},
                          ensure_ascii=False)

    async def navigate(self, url: str) -> str:
        page = await self._pagina()
        if url == "back":
            await page.go_back(wait_until="domcontentloaded", timeout=60000)
        elif url == "forward":
            await page.go_forward(wait_until="domcontentloaded", timeout=60000)
        else:
            if "://" not in url and not url.startswith(("about:", "data:")):
                url = "https://" + url
            await page.goto(url, wait_until="domcontentloaded", timeout=60000)
        return f"Página aberta: {page.url} — {await page.title()}"

    async def get_page_text(self, max_chars: int = LIMITE_TEXTO) -> str:
        page = await self._pagina()
        return (await page.evaluate(_JS_TEXTO))[:max_chars]

    async def javascript_tool(self, text: str, action: str = "javascript_exec") -> str:
        await self._pagina()
        r = await self._cdp.send("Runtime.evaluate", {"expression": text, "replMode": True, "awaitPromise": True,
                                                     "returnByValue": True, "userGesture": True})
        if r.get("exceptionDetails"):
            det = r["exceptionDetails"]
            msg = (det.get("exception") or {}).get("description") or det.get("text") or "erro"
            return f"Erro de JavaScript: {msg}"[:4000]
        valor = r.get("result", {})
        if "value" in valor:
            return json.dumps(valor["value"], ensure_ascii=False)[:LIMITE_TEXTO]
        return valor.get("description") or valor.get("type") or "undefined"

    async def find(self, query: str) -> str:
        page = await self._pagina()
        achados = await page.evaluate(_JS_DESCREVER, [query, False, 20])
        return achados or f'Nada encontrado para "{query}".'

    async def read_page(self, filtro: str = "all", max_chars: int = LIMITE_TEXTO, filter: str | None = None) -> str:  # noqa: A002
        page = await self._pagina()
        so_interativos = (filter or filtro) == "interactive"
        return (await page.evaluate(_JS_DESCREVER, ["", so_interativos, 2000]))[:max_chars]

    async def _alvo(self, ref: str):
        page = await self._pagina()
        loc = page.locator(f'[data-central-ref="{ref}"]')
        if await loc.count() == 0:
            raise ValueError(f"Elemento {ref} não existe mais na página (use find ou read_page de novo).")
        return loc.first

    async def computer(self, action: str, ref: str | None = None, coordinate: list | None = None,
                       text: str | None = None, modifiers: str | None = None, scroll_direction: str | None = None,
                       scroll_amount: int = 3, duration: float = 1, region: list | None = None,
                       start_coordinate: list | None = None, repeat: int = 1, **_ignorado):
        page = await self._pagina()
        mods = _modificadores(modifiers)
        cliques = {"left_click": ("left", 1), "right_click": ("right", 1), "double_click": ("left", 2),
                   "triple_click": ("left", 3)}
        if action in cliques:
            botao, vezes = cliques[action]
            if ref:
                await (await self._alvo(ref)).click(button=botao, click_count=vezes, modifiers=mods, timeout=15000)
            elif coordinate:
                for m in mods:
                    await page.keyboard.down(m)
                await page.mouse.click(coordinate[0], coordinate[1], button=botao, click_count=vezes)
                for m in reversed(mods):
                    await page.keyboard.up(m)
            else:
                raise ValueError("Informe ref ou coordinate para o clique.")
            await page.wait_for_timeout(300)
            return f"{action} feito."
        if action == "hover":
            if ref:
                await (await self._alvo(ref)).hover(timeout=15000)
            elif coordinate:
                await page.mouse.move(coordinate[0], coordinate[1])
            return "hover feito."
        if action == "type":
            await page.keyboard.type(text or "", delay=5)
            return "Texto digitado."
        if action == "key":
            for _ in range(max(1, int(repeat or 1))):
                for combo in (text or "").split():
                    await page.keyboard.press(_tecla(combo))
            return "Teclas enviadas."
        if action == "scroll":
            if coordinate:
                await page.mouse.move(coordinate[0], coordinate[1])
            passo = 120 * int(scroll_amount or 3)
            dx, dy = {"up": (0, -passo), "down": (0, passo), "left": (-passo, 0), "right": (passo, 0)}.get(
                scroll_direction or "down", (0, passo))
            await page.mouse.wheel(dx, dy)
            return "Rolagem feita."
        if action == "scroll_to":
            await (await self._alvo(ref)).scroll_into_view_if_needed(timeout=15000)
            return "Elemento visível."
        if action == "wait":
            await asyncio.sleep(min(float(duration or 1), 30))
            return "Espera feita."
        if action == "left_click_drag":
            await page.mouse.move(*start_coordinate)
            await page.mouse.down()
            await page.mouse.move(*coordinate, steps=10)
            await page.mouse.up()
            return "Arraste feito."
        if action in ("screenshot", "zoom"):
            from mcp.server.mcpserver import Image
            clip = None
            if action == "zoom" and region:
                x0, y0, x1, y1 = region
                clip = {"x": x0, "y": y0, "width": x1 - x0, "height": y1 - y0}
            return Image(data=await page.screenshot(clip=clip, type="png"), format="png")
        raise ValueError(f"Ação desconhecida: {action}")

    async def file_upload(self, paths: list[str], ref: str) -> str:
        await (await self._alvo(ref)).set_input_files(paths)
        return f"{len(paths)} arquivo(s) enviado(s)."

    async def browser_batch(self, actions: list[dict]) -> list:
        saidas: list = []
        for i, item in enumerate(actions or []):
            nome, entrada = item.get("name"), dict(item.get("input") or {})
            entrada.pop("action_summary", None)
            fn = getattr(self, nome, None) if nome in NOMES else None
            if fn is None:
                saidas.append(f"Passo {i + 1}: ferramenta desconhecida {nome!r}. Lote interrompido.")
                break
            try:
                r = await fn(**entrada)
            except Exception as e:  # noqa: BLE001  (para no primeiro erro, como o Claude in Chrome)
                saidas.append(f"Passo {i + 1} ({nome}) falhou: {e}. Lote interrompido.")
                break
            saidas.append(r if not isinstance(r, list) else json.dumps(r, ensure_ascii=False))
        return saidas


NOMES = ("tabs_context_mcp", "navigate", "get_page_text", "javascript_tool", "find", "read_page", "computer",
         "file_upload")


def imagem_base64(img) -> str:
    return base64.b64encode(img.data).decode()
