"""Base da central de ajuda Betha (central/conhecimento): trechos por linha e busca BM25."""
from __future__ import annotations

import math
import re
from collections import Counter
from functools import lru_cache
from pathlib import Path

from .texto import tokens

PASTA = Path(__file__).resolve().parent / "conhecimento"
TODAS = frozenset({"contabil", "tesouraria", "planejamento", "prestacao"})
_PASTA_LINHA = {"contabil": {"contabil"}, "tesouraria": {"tesouraria"}, "planejamento": {"planejamento"},
                "prestacao-de-contas": {"prestacao"}}
K1, B = 1.4, 0.75
TAMANHO_TRECHO = 1800  # trecho maior vira partes: nada da base fica de fora e o pacote leva só o pedaço útil
INDICE = "INDICE.md"  # mapa da base para o agente (gerado por central.indice_conhecimento); não entra na busca


def _partes(corpo: str, limite: int = TAMANHO_TRECHO) -> list[str]:
    """Divide um corpo longo em partes de até `limite` caracteres: entre parágrafos e, num parágrafo grande demais
    (código sem linha em branco), entre linhas."""
    if len(corpo) <= limite:
        return [corpo]
    sep = "\n\n" if re.search(r"\n\s*\n", corpo) else "\n"
    pedacos = re.split(r"\n\s*\n", corpo) if sep == "\n\n" else corpo.split("\n")
    partes, atual = [], ""
    for pedaco in pedacos:
        if len(pedaco) > limite and sep == "\n\n":
            if atual:
                partes.append(atual)
            *meio, atual = _partes(pedaco, limite)
            partes += meio
        elif atual and len(atual) + len(pedaco) + len(sep) > limite:
            partes.append(atual)
            atual = pedaco
        else:
            atual = f"{atual}{sep}{pedaco}" if atual else pedaco
    if atual:
        partes.append(atual)
    return partes


def _linhas_do_arquivo(rel: Path) -> frozenset[str]:
    partes = rel.parts
    if partes[0] == "artefatos" and len(partes) > 1:
        return frozenset(_PASTA_LINHA.get(partes[1], TODAS))
    return frozenset(_PASTA_LINHA.get(partes[0], TODAS))


def _dividir(texto: str, titulo_arquivo: str) -> list[tuple[str, str]]:
    """Divide em ## / ###; o texto antes do primeiro subtítulo vai com o título do arquivo."""
    blocos, titulo, linhas = [], titulo_arquivo, []
    for linha in texto.splitlines():
        m = re.match(r"^#{2,3}\s+(.*)", linha)
        if m:
            if "".join(linhas).strip():
                blocos.append((titulo, "\n".join(linhas).strip()))
            titulo, linhas = f"{titulo_arquivo} › {m.group(1).strip()}", []
        elif not linha.startswith("# "):
            linhas.append(linha)
    if "".join(linhas).strip():
        blocos.append((titulo, "\n".join(linhas).strip()))
    return blocos


@lru_cache(maxsize=1)
def trechos() -> list[dict]:
    saida = []
    for arq in sorted(PASTA.rglob("*.md")):
        rel = arq.relative_to(PASTA)
        if rel.as_posix() == INDICE:
            continue
        texto = arq.read_text(encoding="utf-8")
        m = re.search(r"^#\s+(.*)", texto, re.M)
        titulo_arquivo = m.group(1).strip() if m else arq.stem
        for titulo, corpo in _dividir(texto, titulo_arquivo):
            partes = _partes(corpo)
            for i, parte in enumerate(partes, 1):
                saida.append({"titulo": f"{titulo} (parte {i}/{len(partes)})" if len(partes) > 1 else titulo,
                              "texto": parte, "origem": rel.as_posix(), "linhas": set(_linhas_do_arquivo(rel))})
    return saida


@lru_cache(maxsize=1)
def _indice():
    docs = [Counter(tokens(t["titulo"] + " " + t["titulo"] + " " + t["texto"])) for t in trechos()]
    df = Counter(p for d in docs for p in d)
    media = sum(sum(d.values()) for d in docs) / max(1, len(docs))
    return docs, df, media


def bm25(consulta: list[str], doc: Counter, df: Counter, n: int, media: float) -> float:
    tam = sum(doc.values())
    nota = 0.0
    for p in set(consulta):
        f = doc.get(p, 0)
        if not f:
            continue
        idf = math.log(1 + (n - df[p] + 0.5) / (df[p] + 0.5))
        nota += idf * f * (K1 + 1) / (f + K1 * (1 - B + B * tam / max(1.0, media)))
    return nota


def buscar_trechos(texto: str, linha: str, n: int = 4) -> list[dict]:
    consulta = tokens(texto)
    if not consulta:
        return []
    docs, df, media = _indice()
    notas = []
    for t, d in zip(trechos(), docs):
        if linha in t["linhas"] or linha not in TODAS:
            nota = bm25(consulta, d, df, len(docs), media)
            if nota > 0:
                notas.append((nota, t))
    notas.sort(key=lambda x: -x[0])
    return [{"titulo": t["titulo"], "texto": t["texto"], "origem": t["origem"]} for _, t in notas[:n]]
