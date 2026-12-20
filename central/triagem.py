"""Triagem sem IA: de que linha é o atendimento e quão difícil parece."""
from __future__ import annotations

from .texto import normalizar

LINHAS = ("contabil", "tesouraria", "planejamento", "prestacao")
LINHAS_AUTOMATICAS = {"contabil", "tesouraria", "planejamento"}
NOMES = {"contabil": "Contábil", "tesouraria": "Tesouraria", "planejamento": "Planejamento",
         "prestacao": "Prestação de contas", "sem_linha": "Sem linha"}

TERMOS = {
    "contabil": ("empenh", "liquid", "reserva", "bloquei", "dotac", "restos a pagar", "balancete", "escritur",
                 "lancament", "encerrament", "pcasp", "natureza", "anexo", "estorn", "contabil"),
    "tesouraria": ("pagament", "conciliac", "cnab", "remessa", "retorno", "obn", "banc", "bordero", "transferenc",
                   "extrato", "tesourar", "despesa extra", "baixa"),
    "planejamento": ("ppa", "ldo", "loa", "credito adicional", "suplementac", "pecas", "virada", "planejament",
                     "programa", "metas"),
    "prestacao": ("sfinge", "sim-am", "siope", "siops", "reinf", "siconfi", "tce", "prestac"),
}
PESO = {"prestacao": 2}  # nomes de obrigações (e-Sfinge, SIOPE, Reinf...) são sinal forte
_PALAVRA_CURTA ={"ppa", "ldo", "loa", "obn", "tce"}  # siglas: só como palavra inteira

PALAVRAS_DIFICEIS = ("implanta", "migra", "integra", "erro", "rejeit", "falha", "inconsist", "bloque", "reinf",
                     "siope", "siops", "sfinge")
PALAVRAS_FACEIS = ("duvida", "como ", "orienta", "senha", "acesso", "imprimir")


def _conta(texto: str, termo: str) -> int:
    if termo in _PALAVRA_CURTA:
        return texto.replace("-", " ").split().count(termo)
    return texto.count(termo)


def linha_de(titulo: str, categoria: str, descricao: str, fila: str) -> str:
    """Linha pela contagem de termos; categoria com o nome da linha soma 3. Empate ou nada = sem_linha.

    A fila não conta: a fila do time se chama "Contábil - Fila de atendimento" e recebe tickets de todas as linhas."""
    texto = " " + normalizar(f"{titulo} {descricao}") + " "
    for ch in ",.;:!?()/\n\t":
        texto = texto.replace(ch, " ")
    extra = normalizar(categoria)
    pontos = {}
    for linha, termos in TERMOS.items():
        p = sum(_conta(texto, t) for t in termos) * PESO.get(linha, 1)
        if any(t in extra for t in termos[-2:]) or linha in extra:
            p += 3
        pontos[linha] = p
    melhor = max(pontos.values())
    if melhor == 0:
        return "sem_linha"
    vencedoras = [l for l, p in pontos.items() if p == melhor]
    if len(vencedoras) == 1:
        return vencedoras[0]
    # empate: decide quem pontua mais no título (o assunto costuma nomear o sistema/obrigação)
    so_titulo = " " + normalizar(titulo) + " "
    no_titulo = {l: sum(_conta(so_titulo, t) for t in TERMOS[l]) * PESO.get(l, 1) for l in vencedoras}
    topo = max(no_titulo.values())
    lideres = [l for l, p in no_titulo.items() if p == topo]
    return lideres[0] if topo and len(lideres) == 1 else "sem_linha"


def dificuldade(titulo: str, categoria: str, descricao: str) -> int:
    """1 a 5 por regra (do projeto antigo: avaliacao.dificuldade_por_regra)."""
    texto = normalizar(f"{titulo} {categoria} {descricao}")
    nivel = 2
    if any(p in texto for p in PALAVRAS_DIFICEIS):
        nivel += 1
    if "implanta" in texto or "migra" in texto:
        nivel += 1
    if len(descricao or "") > 1500:
        nivel += 1
    if any(p in texto for p in PALAVRAS_FACEIS) and nivel <= 2:
        nivel = 1
    return max(1, min(5, nivel))
