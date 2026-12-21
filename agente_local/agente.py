"""Agente local da Central de Atendimentos: pega pacotes JSON na Central, roda o Claude Code (plano do usuário)
e devolve o resultado em JSON.

Regra da Central (spec 7.3a): toda chamada usa --json-schema com o contrato que vem no pacote, e o resultado é
conferido de novo pela Central. Só biblioteca padrão.

Uso:  .venv\\Scripts\\python agente_local\\agente.py            (fica rodando)
      .venv\\Scripts\\python agente_local\\agente.py --uma-vez  (processa um pacote e sai)
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import NamedTuple

RAIZ = Path(__file__).resolve().parent.parent
CONHECIMENTO = RAIZ / "central" / "conhecimento"  # o Claude roda aqui: pode usar Grep/Read na central de ajuda
TEMPO_MAXIMO = 600
TEMPO_MAXIMO_ARTEFATO = 3600  # uma demanda no Studio leva de 10 a 60 min
ARTEFATOS_PADRAO = RAIZ.parent.parent / "artefatos-betha"
# o agente de artefatos escreve no repositório dele (demanda, lição, commit, push, PR) e opera o Studio pelo
# navegador da Central; o CLAUDE.md dele limita o que pode fazer no Studio
FERRAMENTAS_ARTEFATO = ("mcp__studio,Skill,Read,Write,Edit,Glob,Grep,TodoWrite,"
                        "Bash(git *),Bash(gh *),Bash(py *),Bash(python *),Bash(ls *),Bash(cp *),Bash(mkdir *)")
INTERVALO = 5
PEDIDO_SO_JSON = ("Sua última resposta não estava no formato pedido. Responda de novo SOMENTE com o objeto JSON "
                  "no formato do contrato, sem nenhum texto antes ou depois.")
_LIMITE = re.compile(r"(?i)usage limit|limit reached|rate limit|hit your limit|limite de uso")


class ChaveRecusada(Exception):
    pass


class Config(NamedTuple):
    claude: str
    modelo: str
    pasta: Path
    central: str = "http://127.0.0.1:8000"
    chave: str = ""
    artefatos: Path = ARTEFATOS_PADRAO
    modelo_artefatos: str = "sonnet"


def carregar_config() -> Config:
    env = {}
    arq_env = RAIZ / ".env"
    if arq_env.exists():
        for linha in arq_env.read_text(encoding="utf-8").splitlines():
            if "=" in linha and not linha.lstrip().startswith("#"):
                k, v = linha.split("=", 1)
                env[k.strip()] = v.strip()
    pega = lambda k, p: os.environ.get(k) or env.get(k) or p  # noqa: E731
    pasta = Path(pega("CENTRAL_PASTA_DADOS", str(RAIZ / "dados")))
    chave_arq = pasta / "chave.txt"
    return Config(
        claude=pega("CLAUDE_CAMINHO", str(Path.home() / ".local" / "bin" / "claude.exe")),
        modelo=pega("CLAUDE_MODELO", "sonnet"),
        pasta=pasta,
        central=pega("CENTRAL_URL", "http://127.0.0.1:8000").rstrip("/"),
        chave=chave_arq.read_text(encoding="utf-8").strip() if chave_arq.exists() else "",
        artefatos=Path(pega("ARTEFATOS_PASTA", str(ARTEFATOS_PADRAO))),
        modelo_artefatos=pega("CLAUDE_MODELO_ARTEFATOS", "sonnet"),
    )


def extrair_json(texto: str) -> dict:
    """Pega o objeto JSON da resposta, mesmo com cercas ```json ou texto em volta."""
    t = (texto or "").strip()
    t = re.sub(r"^```(?:json)?\s*|\s*```$", "", t)
    try:
        v = json.loads(t)
        if isinstance(v, dict):
            return v
    except json.JSONDecodeError:
        pass
    decodificador = json.JSONDecoder()
    melhor = None
    for i, ch in enumerate(t):
        if ch != "{":
            continue
        try:
            v, fim = decodificador.raw_decode(t[i:])
        except json.JSONDecodeError:
            continue
        if isinstance(v, dict) and (melhor is None or fim > melhor[1]):
            melhor = (v, fim)
    if melhor is None:
        raise ValueError("A resposta do Claude não tem um objeto JSON.")
    return melhor[0]


def _python_da_central() -> str:
    venv = RAIZ / ".venv" / "Scripts" / "python.exe"
    return str(venv) if venv.exists() else sys.executable


def config_mcp_navegador(cfg: Config) -> Path:
    arq = cfg.pasta / "sessoes" / "mcp-navegador.json"
    arq.parent.mkdir(parents=True, exist_ok=True)
    arq.write_text(json.dumps({"mcpServers": {"studio": {
        "command": _python_da_central(), "args": ["-m", "navegador.servidor"], "cwd": str(RAIZ),
        "env": {"PYTHONPATH": str(RAIZ), "PYTHONIOENCODING": "utf-8"}}}},
        ensure_ascii=False, indent=2), encoding="utf-8")
    return arq


def montar_comando(cfg: Config, sistema_arq: str, contrato: dict, sessao: str, artefato: bool = False,
                   pasta_anexos: str = "") -> list[str]:
    cmd = [cfg.claude, "-p", "--output-format", "json", "--json-schema", json.dumps(contrato, ensure_ascii=False)]
    if pasta_anexos:  # prints e PDFs que o técnico mandou na conversa: o agente só pode ler esta pasta a mais
        cmd += ["--add-dir", pasta_anexos]
    cmd += ["--strict-mcp-config", "--model", cfg.modelo_artefatos if artefato else cfg.modelo,
            "--append-system-prompt-file", sistema_arq]
    if artefato:
        cmd += ["--mcp-config", str(config_mcp_navegador(cfg)), "--allowedTools", FERRAMENTAS_ARTEFATO,
                "--permission-mode", "acceptEdits"]
    else:
        cmd += ["--allowedTools", "Read,Grep,Glob,WebFetch"]
    if sessao:
        cmd += ["--resume", sessao]
    return cmd


def _chamar(cfg: Config, sistema: str, contrato: dict, sessao: str, entrada: str, executar,
            artefato: bool = False, pasta_anexos: str = "") -> tuple[dict, str]:
    """Roda o Claude Code uma vez. Devolve (saída JSON do CLI, texto bruto para diagnóstico)."""
    r = executar(montar_comando(cfg, sistema, contrato, sessao, artefato, pasta_anexos), input=entrada,
                 capture_output=True,
                 text=True, encoding="utf-8", errors="replace",
                 timeout=TEMPO_MAXIMO_ARTEFATO if artefato else TEMPO_MAXIMO,
                 cwd=str(cfg.artefatos if artefato else CONHECIMENTO))
    bruto = (r.stdout or "") + "\n" + (r.stderr or "")
    try:
        return json.loads(r.stdout), bruto
    except (json.JSONDecodeError, TypeError):
        return {"result": r.stdout or "", "is_error": r.returncode != 0}, bruto


def _resultado(saida: dict) -> dict:
    if isinstance(saida.get("structured_output"), dict):
        return saida["structured_output"]
    return extrair_json(str(saida.get("result") or ""))


def rodar(pacote: dict, cfg: Config, executar=subprocess.run) -> dict:
    pid = pacote["pacote_id"]
    artefato = pacote.get("tipo") == "artefato"
    if artefato and not (cfg.artefatos / "CLAUDE.md").exists():
        return {"pacote_id": pid, "erro": f"Não encontrei o repositório artefatos-betha em {cfg.artefatos} "
                                          "(defina ARTEFATOS_PASTA no .env)."}
    tempo = TEMPO_MAXIMO_ARTEFATO if artefato else TEMPO_MAXIMO
    agente_info = pacote.get("agente") or {}
    (cfg.pasta / "sessoes").mkdir(parents=True, exist_ok=True)
    sistema = cfg.pasta / "sessoes" / f"{agente_info.get('linha') or 'geral'}.md"
    sistema.write_text(agente_info.get("instrucoes") or "", encoding="utf-8")
    contrato = pacote["contrato"]
    enviado = {k: v for k, v in pacote.items() if k not in ("contrato", "sessao")}
    enviado["agente"] = {k: v for k, v in agente_info.items() if k != "instrucoes"}
    entrada = ("Pedido de artefato da Central (siga o CLAUDE.md desta pasta; termine com o JSON do contrato):\n"
               if artefato else "Pacote de atendimento (responda só com o JSON do contrato):\n") + json.dumps(
        enviado, ensure_ascii=False)
    sessao = pacote.get("sessao") or ""
    pasta_anexos = str(pacote.get("pasta_anexos") or "")
    try:
        saida, bruto = _chamar(cfg, str(sistema), contrato, sessao, entrada, executar, artefato, pasta_anexos)
    except subprocess.TimeoutExpired:
        return {"pacote_id": pid, "erro": f"O Claude passou de {tempo // 60} minutos sem terminar."}
    except OSError as e:
        return {"pacote_id": pid, "erro": f"Não consegui abrir o Claude Code ({cfg.claude}): {e}"}
    sessao = saida.get("session_id") or sessao
    try:  # resposta válida vem primeiro: um texto que fale de "rate limit" não é o limite do plano
        return {"pacote_id": pid, "resultado": _resultado(saida), "sessao": sessao}
    except ValueError:
        pass
    texto = str(saida.get("result") or "")
    if _LIMITE.search(texto) or (saida.get("is_error") and _LIMITE.search(bruto)):
        return {"pacote_id": pid, "erro": "limite"}
    if saida.get("is_error"):  # falha do próprio Claude Code (login, travou...): mostra a causa, sem gastar outra
        return {"pacote_id": pid, "erro": f"O Claude Code falhou: {(texto or bruto).strip()[:300]}", "sessao": sessao}
    for tentativa in range(2):
        try:
            return {"pacote_id": pid, "resultado": _resultado(saida), "sessao": sessao}
        except ValueError:
            if tentativa == 1 or not sessao:
                break
            saida, bruto = _chamar(cfg, str(sistema), contrato, sessao, PEDIDO_SO_JSON, executar, artefato,
                                   pasta_anexos)
            sessao = saida.get("session_id") or sessao
    return {"pacote_id": pid, "erro": "O Claude não respondeu em JSON no formato do contrato.", "sessao": sessao}


# ---------- conversa com a Central ----------

def _http(cfg: Config, metodo: str, caminho: str, corpo: dict | None = None) -> tuple[int, dict]:
    dados = json.dumps(corpo).encode("utf-8") if corpo is not None else None
    req = urllib.request.Request(cfg.central + caminho, data=dados, method=metodo, headers={
        "Authorization": f"Bearer {cfg.chave}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read() or b"{}")
        except json.JSONDecodeError:
            return e.code, {}


def _postar(cfg: Config, corpo: dict) -> tuple[int, dict]:
    """POST do resultado, com até 3 tentativas em falha passageira (rede, 5xx, banco ocupado)."""
    status, resp = 0, {}
    for tentativa in range(3):
        try:
            status, resp = _http(cfg, "POST", "/api/agente/resultado", corpo)
        except (urllib.error.URLError, ConnectionError, TimeoutError):
            status, resp = 0, {}
        if status and status < 500:
            return status, resp
        time.sleep(2 * (tentativa + 1))
    return status, resp


def processar_um(cfg: Config, fila: str = "") -> bool:
    status, resp = _http(cfg, "GET", "/api/agente/trabalho" + (f"?fila={fila}" if fila else ""))
    if status == 401:
        raise ChaveRecusada()
    pacote = (resp or {}).get("pacote")
    if not pacote:
        return False
    passo = "Agente de artefatos trabalhando no Studio" if fila == "artefatos" else "Analisando com o Claude"
    _http(cfg, "POST", "/api/agente/andamento", {"pacote_id": pacote["pacote_id"], "passo": passo})
    r = rodar(pacote, cfg)
    status, resp = _postar(cfg, r)
    if status == 422:
        detalhe = str((resp or {}).get("detail", ""))[:300]
        if r.get("sessao"):
            # a Central conferiu o contrato e recusou: uma nova tentativa, dizendo o que faltou
            corrigir = dict(pacote, sessao=r["sessao"], pedido_do_usuario=f"{PEDIDO_SO_JSON} Erros: {detalhe}")
            r = rodar(corrigir, cfg)
            status, resp = _postar(cfg, r)
        if status == 422:  # sempre fecha o pacote: nunca fica preso nem roda de novo sozinho
            r = {"pacote_id": pacote["pacote_id"], "erro": f"Resposta fora do contrato: {detalhe}"}
            _postar(cfg, r)
    print(time.strftime("%H:%M:%S"), "pacote", pacote["pacote_id"], "->", "erro: " + r["erro"] if "erro" in r else "ok",
          flush=True)
    return True


def _laco_fila(fila: str, uma_vez: bool) -> None:
    cfg = carregar_config()
    while True:
        try:
            fez = processar_um(cfg, fila)
            if uma_vez:
                return
        except (urllib.error.URLError, ConnectionError, TimeoutError):
            if fila == "":
                print("Central fora do ar; tento de novo em instantes.", flush=True)
            fez = False
        except ChaveRecusada:
            if fila == "":
                print("A Central ainda não aceitou a chave (primeira subida?); tento de novo em 10 s.", flush=True)
            time.sleep(10)
            cfg = carregar_config()
            continue
        except Exception as e:  # noqa: BLE001  (uma falha inesperada não derruba o agente)
            print(time.strftime("%H:%M:%S"), f"fila {fila or 'rascunhos'}: erro inesperado: {e}", flush=True)
            fez = False
        if not fez:
            time.sleep(INTERVALO)


def laco(uma_vez: bool = False) -> None:
    for fluxo in (sys.stdout, sys.stderr):
        try:
            fluxo.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    cfg = carregar_config()
    print(f"Agente local da Central: {cfg.central} · Claude Code em {cfg.claude} · modelo {cfg.modelo}", flush=True)
    if not uma_vez:
        print(f"Agente de artefatos: {cfg.artefatos} · modelo {cfg.modelo_artefatos}", flush=True)
        import threading
        threading.Thread(target=_laco_fila, args=("artefatos", False), daemon=True, name="artefatos").start()
    while True:
        try:
            fez = processar_um(cfg)
            if uma_vez:
                return
        except (urllib.error.URLError, ConnectionError, TimeoutError):
            print("Central fora do ar; tento de novo em instantes.", flush=True)
            fez = False
        except ChaveRecusada:
            print("A Central ainda não aceitou a chave (primeira subida?); tento de novo em 10 s.", flush=True)
            time.sleep(10)
            cfg = carregar_config()
            continue
        if not fez:
            time.sleep(INTERVALO)


if __name__ == "__main__":
    laco(uma_vez="--uma-vez" in sys.argv)
