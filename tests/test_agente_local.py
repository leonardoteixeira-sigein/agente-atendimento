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
