"""Gera central/conhecimento/INDICE.md: o mapa da base para o agente ler só o trecho que precisa.

Para cada arquivo: tamanho e linhas; nos grandes, os títulos ## e ### com a linha onde começam, para o agente
usar Read com offset/limit em vez de abrir 100 KB inteiros (≈ 30 mil tokens).

Uso:  .venv\\Scripts\\python -m central.indice_conhecimento        (regrava o INDICE.md)
"""
from __future__ import annotations

import re
import sys

from .central_ajuda import INDICE, PASTA

GRANDE = 12_000  # bytes: a partir daqui o índice lista as seções com as linhas


def gerar() -> str:
    linhas = ["# Índice da base de conhecimento", "",
              "Gerado por `python -m central.indice_conhecimento`; não edite à mão.",
              "Arquivos grandes: abra só a seção, com Read offset=<linha> limit=<linhas da seção>, "
              "ou use Grep -n com o termo e leia em volta.", ""]
    pasta_atual = None
    for arq in sorted(PASTA.rglob("*.md")):
        rel = arq.relative_to(PASTA).as_posix()
        if rel == INDICE:
            continue
        pasta = rel.rsplit("/", 1)[0] if "/" in rel else "."
        if pasta != pasta_atual:
            linhas += ["", f"## {pasta}/", ""]
            pasta_atual = pasta
        texto = arq.read_text(encoding="utf-8")
        conteudo = texto.splitlines()
        m = re.search(r"^#\s+(.*)", texto, re.M)
        titulo = m.group(1).strip() if m else arq.stem
        tamanho = len(texto.encode("utf-8"))
        linhas.append(f"- `{rel}` — {titulo} ({round(tamanho / 1024)} KB, {len(conteudo)} linhas)")
        if tamanho < GRANDE:
            continue
        secoes = [(i, re.match(r"^(#{2,3})\s+(.*)", l)) for i, l in enumerate(conteudo, 1)]
        secoes = [(i, len(mt.group(1)), mt.group(2).strip()) for i, mt in secoes if mt]
        for n, (i, nivel, nome) in enumerate(secoes):
            fim = secoes[n + 1][0] - 1 if n + 1 < len(secoes) else len(conteudo)
            recuo = "  " if nivel == 2 else "    "
            linhas.append(f"{recuo}- L{i}–{fim}: {nome}")
    return "\n".join(linhas).rstrip() + "\n"


def gravar() -> bool:
    """Regrava o índice; devolve True se mudou."""
    novo = gerar()
    arq = PASTA / INDICE
    if arq.exists() and arq.read_text(encoding="utf-8") == novo:
        return False
    arq.write_text(novo, encoding="utf-8", newline="\n")
    return True


if __name__ == "__main__":
    mudou = gravar()
    sys.stdout.reconfigure(encoding="utf-8")
    print(f"{PASTA / INDICE}: {'atualizado' if mudou else 'já estava em dia'}")
