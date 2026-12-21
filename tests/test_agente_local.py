import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "agente_local"))
import agente  # noqa: E402

CONTRATO = {"type": "object", "properties": {"resposta": {"type": "string"}}, "required": ["resposta"]}
PACOTE = {"pacote_id": "p1", "tipo": "conversa", "sessao": "", "contrato": CONTRATO,
          "agente": {"linha": "contabil", "instrucoes": "Você é o Agente Contábil."},
          "atendimento": {"titulo": "t"}}
CFG = agente.Config(claude="claude.exe", modelo="sonnet", pasta=Path("."))


def _saida(result: str, sessao="s1", erro=False):
    return SimpleNamespace(returncode=0, stderr="",
                           stdout=json.dumps({"type": "result", "result": result, "session_id": sessao,
                                              "is_error": erro}))


class Executar:
    def __init__(self, *saidas):
        self.saidas, self.chamadas = list(saidas), []

    def __call__(self, cmd, **k):
        self.chamadas.append((cmd, k.get("input", "")))
        return self.saidas.pop(0)


def test_extrair_json_com_cerca():
    assert agente.extrair_json('```json\n{"a": 1}\n```') == {"a": 1}


def test_extrair_json_texto_em_volta():
    assert agente.extrair_json('Aqui está: {"a": {"b": 2}} pronto') == {"a": {"b": 2}}


def test_extrair_json_invalido_levanta():
    with pytest.raises(ValueError):
        agente.extrair_json("sem json aqui")


def test_comando_tem_json_schema():
    cmd = agente.montar_comando(CFG, "sist.md", CONTRATO, "")
    i = cmd.index("--json-schema")
    assert json.loads(cmd[i + 1]) == CONTRATO
    assert "--strict-mcp-config" in cmd
    assert cmd[cmd.index("--model") + 1] == "sonnet"
    assert "--resume" not in cmd


def test_comando_resume():
    cmd = agente.montar_comando(CFG, "sist.md", CONTRATO, "s9")
    assert cmd[cmd.index("--resume") + 1] == "s9"


def test_rodar_ok(tmp_path):
    ex = Executar(_saida('{"resposta": "oi"}'))
    r = agente.rodar(PACOTE, CFG._replace(pasta=tmp_path), executar=ex)
    assert r == {"pacote_id": "p1", "resultado": {"resposta": "oi"}, "sessao": "s1"}
    entrada = ex.chamadas[0][1]
    assert "contrato" not in json.loads(entrada.split("\n", 1)[1])
    assert (tmp_path / "sessoes" / "contabil.md").read_text(encoding="utf-8").startswith("Você é o Agente")


def test_rodar_retenta_quando_nao_e_json(tmp_path):
    ex = Executar(_saida("Claro! Vou analisar."), _saida('{"resposta": "oi"}'))
    r = agente.rodar(PACOTE, CFG._replace(pasta=tmp_path), executar=ex)
    assert r["resultado"] == {"resposta": "oi"}
    assert len(ex.chamadas) == 2
    assert "--resume" in ex.chamadas[1][0]


def test_rodar_desiste_depois_de_duas(tmp_path):
    ex = Executar(_saida("texto"), _saida("de novo texto"))
    r = agente.rodar(PACOTE, CFG._replace(pasta=tmp_path), executar=ex)
    assert "erro" in r and "JSON" in r["erro"]


def test_rodar_limite(tmp_path):
    ex = Executar(_saida("Claude usage limit reached. Your limit will reset at 3pm.", erro=True))
    r = agente.rodar(PACOTE, CFG._replace(pasta=tmp_path), executar=ex)
    assert r["erro"] == "limite"


def test_rodar_usa_structured_output(tmp_path):
    saida = SimpleNamespace(returncode=0, stderr="", stdout=json.dumps(
        {"result": "", "structured_output": {"resposta": "x"}, "session_id": "s2"}))
    r = agente.rodar(PACOTE, CFG._replace(pasta=tmp_path), executar=Executar(saida))
    assert r["resultado"] == {"resposta": "x"}


def test_claude_roda_na_pasta_da_central_de_ajuda(tmp_path):
    vistos = {}

    def ex(cmd, **k):
        vistos.update(k)
        return _saida('{"resposta": "oi"}')

    agente.rodar(PACOTE, CFG._replace(pasta=tmp_path), executar=ex)
    assert Path(vistos["cwd"]) == agente.RAIZ / "central" / "conhecimento"


def test_chave_recusada_nao_derruba_o_laco(monkeypatch):
    chamadas = {"n": 0}

    def http(cfg, metodo, caminho, corpo=None):
        chamadas["n"] += 1
        if chamadas["n"] == 1:
            return 401, {}
        return 200, {"pacote": None}

    monkeypatch.setattr(agente, "_http", http)
    monkeypatch.setattr(agente, "carregar_config", lambda: CFG)
    monkeypatch.setattr(agente.time, "sleep", lambda s: None)
    agente.laco(uma_vez=True)
    assert chamadas["n"] == 2


PACOTE_ART = {"pacote_id": "a1", "tipo": "artefato", "sessao": "", "contrato": CONTRATO,
              "agente": {"linha": "artefatos", "instrucoes": "Chamado pela Central."},
              "pedido": {"titulo": "Restos a pagar"}, "mensagem_do_tecnico": "", "ticket": {"numero": "70815"}}


def test_artefato_roda_no_artefatos_betha_com_o_navegador_da_central(tmp_path):
    pasta_art = tmp_path / "artefatos-betha"
    pasta_art.mkdir()
    (pasta_art / "CLAUDE.md").write_text("# Agente de artefatos", encoding="utf-8")
    vistos = {}

    def ex(cmd, **k):
        vistos["cmd"], vistos["k"] = cmd, k
        return _saida('{"resposta": "ok"}')

    cfg = CFG._replace(pasta=tmp_path, artefatos=pasta_art)
    r = agente.rodar(PACOTE_ART, cfg, executar=ex)
    assert r["resultado"] == {"resposta": "ok"}
    cmd = vistos["cmd"]
    assert Path(vistos["k"]["cwd"]) == pasta_art
    assert vistos["k"]["timeout"] >= 3600
    ferramentas = cmd[cmd.index("--allowedTools") + 1]
    assert "mcp__studio" in ferramentas and "Skill" in ferramentas and "Bash(git *)" in ferramentas
    assert cmd[cmd.index("--permission-mode") + 1] == "acceptEdits"
    assert "--chrome" not in cmd
    mcp = json.loads(Path(cmd[cmd.index("--mcp-config") + 1]).read_text(encoding="utf-8"))
    servidor = mcp["mcpServers"]["studio"]
    assert servidor["args"] == ["-m", "navegador.servidor"] and Path(servidor["cwd"]) == agente.RAIZ
    # o Claude Code não usa o cwd do servidor: o caminho da Central vai no PYTHONPATH
    assert Path(servidor["env"]["PYTHONPATH"]) == agente.RAIZ
    assert "Restos a pagar" in vistos["k"]["input"]


def test_artefato_sem_a_pasta_do_repositorio_vira_erro(tmp_path):
    cfg = CFG._replace(pasta=tmp_path, artefatos=tmp_path / "nao-existe")
    r = agente.rodar(PACOTE_ART, cfg, executar=Executar())
    assert "artefatos-betha" in r["erro"]


def test_linha_continua_sem_ferramentas_de_escrita(tmp_path):
    vistos = {}

    def ex(cmd, **k):
        vistos["cmd"] = cmd
        return _saida('{"resposta": "ok"}')

    agente.rodar(PACOTE, CFG._replace(pasta=tmp_path), executar=ex)
    assert vistos["cmd"][vistos["cmd"].index("--allowedTools") + 1] == "Read,Grep,Glob,WebFetch"
    assert "--mcp-config" not in vistos["cmd"]


def test_fila_de_artefatos_pede_so_artefatos(monkeypatch):
    pedidos = []

    def http(cfg, metodo, caminho, corpo=None):
        pedidos.append(caminho)
        return 200, {"pacote": None}

    monkeypatch.setattr(agente, "_http", http)
    assert agente.processar_um(CFG, fila="artefatos") is False
    assert pedidos == ["/api/agente/trabalho?fila=artefatos"]


def test_comando_libera_a_pasta_de_anexos(tmp_path):
    ex = Executar(_saida('{"resposta": "vi o print"}'))
    agente.rodar({**PACOTE, "pasta_anexos": str(tmp_path / "anexos" / "abc")}, CFG._replace(pasta=tmp_path),
                 executar=ex)
    cmd = ex.chamadas[0][0]
    assert cmd[cmd.index("--add-dir") + 1] == str(tmp_path / "anexos" / "abc")
    assert cmd[cmd.index("--add-dir") + 2].startswith("--")  # a lista de pastas termina antes da próxima opção


def test_comando_sem_anexos_nao_libera_pasta(tmp_path):
    ex = Executar(_saida('{"resposta": "oi"}'))
    agente.rodar(PACOTE, CFG._replace(pasta=tmp_path), executar=ex)
    assert "--add-dir" not in ex.chamadas[0][0]
