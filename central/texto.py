"""Texto para busca: sem acento, minúsculas, sinônimos do suporte Betha e códigos (naturezas, contas, fontes).

Adaptado do projeto antigo (grimorio.normalizar e motor.tokens), sem dependência de banco.
"""
from __future__ import annotations

import re
import unicodedata

PARADAS = set("""
a o e de da do das dos em no na nos nas um uma uns umas para por com sem que se ao aos as os
ou mais menos como quando onde qual quais ser ter esta este esse essa isso isto pelo pela pelos
pelas sobre entre ate apos antes depois foi sao era sua seu suas seus nao sim ja tambem muito
cliente ticket tickets atendimento agente
""".split())

# sinônimos do suporte Betha: todas as formas viram a mesma palavra
SINONIMOS = [
    (r"restos? a pagar|\brpnp\b|\brpp\b|\brp\b", " restosapagar "),
    (r"creditos? (adicionais|adicional|suplementar(es)?|especial|especiais|extraordinari[oa]s?)|suplementac\w*|"
     r"alterac\w* orcamentari\w*|remanejament\w*|transposic\w*", " alteracaoorcamentaria "),
    (r"\bempenh\w*", " empenho "), (r"\bliquid\w*", " liquidacao "), (r"\barrecad\w*", " arrecadacao "),
    (r"\bpag(amento|amentos|ar|o|os|ou|ando)\b", " pagamento "),
    (r"\bfundeb\b|\b1\.?54[0-3]\b", " fundeb "), (r"efd[- ]?reinf|\breinf\b", " reinf "),
    (r"novo ?sigfis|\bsigfis\b", " sigfis "), (r"concilia\w*", " conciliacao "),
    (r"encerramento d[oe] exercicio|virada (do|de) (ano|exercicio)|fechamento (do|de) exercicio|"
     r"encerrar o exercicio|iniciar o exercicio|abertura do exercicio", " encerramentoexercicio "),
    (r"periodo financeiro", " periodofinanceiro "), (r"periodo contabil|periodos contabeis", " periodocontabil "),
    (r"\bbalancetes?\b", " balancete "), (r"\brreo\b|\brgf\b|\blrf\b|responsabilidade fiscal", " lrf "),
    (r"\bfornecedor\w*|\bcredor\w*", " credor "), (r"orde(?:m|ns) bancari\w*|\bob\b", " ordembancaria "),
    (r"despesas? extra\w*|extraorcamentari\w*", " despesaextra "), (r"retenc\w*|consignac\w*", " retencao "),
    (r"escritur\w*|inconsistent\w*|nao escriturad\w*", " escrituracao "), (r"\bdotac\w*", " dotacao "),
    (r"\bmsc\b|matriz de saldos", " msc "), (r"\bsiconfi\b", " siconfi "), (r"\bsiope\b", " siope "),
    (r"\bsiops\b", " siops "), (r"e-?sfinge", " esfinge "), (r"tesourari\w*", " tesouraria "),
    (r"\bppa\b|\bldo\b|\bloa\b|planejamento", " planejamento "), (r"natureza(s)? de receita", " naturezareceita "),
    (r"natureza(s)? de despesa", " naturezadespesa "), (r"fontes? de recursos?|destinac\w* de recursos?", " fonte "),
    (r"\bpatrimoni\w*|imobilizad\w*|depreciac\w*", " patrimonio "), (r"\bfolha\b", " folha "),
    (r"\bremessa\w*|\bcnab\w*", " remessa "), (r"\bscripts?\b|\bbfc\b", " script "),
    (r"\bcomponentes?\b|fonte dinamica", " componente "), (r"\bpix\b", " pix "),
    (r"nao (consigo|consegue|conseguimos)|nao (esta|estao) (aparecendo|funcionando)|\berro\w*|\bfalha\w*",
     " problema "),
]
_SIN = [(re.compile(a), b) for a, b in SINONIMOS]
_EXTRAS = set("""ola bom dia boa tarde noite obrigado obrigada att atenciosamente prezado prezada favor gentileza
poderia podem pode preciso precisamos gostaria verificar segue anexo conforme assunto municipal municipio sistema
betha cloud suporte retorno contato aguardo caso hoje ontem semana grato grata tudo bem fazer faco feito
duvida duvidas consigo conseguir consegue informar informe solicito solicitamos necessario nome cpf cnpj
telefone link documento""".split())


def normalizar(texto: str | None) -> str:
    sem_acento = unicodedata.normalize("NFKD", texto or "").encode("ascii", "ignore").decode()
    return sem_acento.lower()


def _radical(p: str) -> str:
    if len(p) > 5 and p.endswith("coes"):
        return p[:-4] + "cao"
    if len(p) > 5 and p.endswith("oes"):
        return p[:-3] + "ao"
    if len(p) > 4 and p.endswith("s") and not p.endswith("ss"):
        return p[:-1]
    return p


def codigos(texto: str) -> list[str]:
    """Naturezas/contas (3.3.90.39), fontes (1.540.0000), naturezas sem pontos (339039) e anexos."""
    saida = []
    for m in re.finditer(r"\b\d(?:[.\-]\d{1,4}){2,7}\b", texto):
        dig = re.sub(r"\D", "", m.group(0))
        if 4 <= len(dig) <= 16:
            saida += [f"cod{dig}", f"cod{dig[:4]}"] + ([f"cod{dig[:6]}"] if len(dig) > 6 else [])
    for m in re.finditer(r"\b\d{6,8}\b", texto):
        saida += [f"cod{m.group(0)}", f"cod{m.group(0)[:4]}"]
    for m in re.finditer(r"(?i)\banexo\s*(\d{1,2})\b", texto):
        saida.append(f"anexo{m.group(1)}")
    return saida


def tokens(texto: str | None) -> list[str]:
    t = normalizar(texto)
    for rx, rep in _SIN:
        t = rx.sub(rep, t)
    ps = [_radical(p) for p in re.findall(r"[a-z][a-z0-9]{2,}", t) if p not in PARADAS and p not in _EXTRAS]
    return ps + codigos(texto or "")
