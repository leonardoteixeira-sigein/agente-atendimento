"""LGPD: tira dados pessoais do que vira conhecimento reutilizável (decisões, lições, soluções, sugestões).

O que é removido (trocado por uma etiqueta):
- CPF, CNPJ (formatados ou com o rótulo), RG, título de eleitor/PIS/matrícula (com rótulo);
- e-mail, telefone/celular/WhatsApp, CEP;
- dados bancários (agência, conta, chave PIX);
- links com identificadores (anexos, arquivos de chat, links com parâmetros);
- nomes de pessoas: os que a Central conhece (solicitante, contato do chat, autores dos trâmites, usuários) e os que
  aparecem em saudação ("Olá, Maria", "Bom dia João") ou assinatura ("Atenciosamente,\\nMaria Souza").

O que NÃO é removido (não é dado pessoal e é necessário para a resposta): nomes de entidades públicas, contas do
PCASP, naturezas, fontes de recursos, valores, números de ticket, caminhos de menu, links da central de ajuda.

As regras são de propósito conservadoras: na dúvida entre um código contábil e um documento, fica o código.
"""
from __future__ import annotations

import re

ETIQUETAS = {
    "cpf": "[CPF]", "cnpj": "[CNPJ]", "rg": "[RG]", "doc": "[documento]", "email": "[e-mail]",
    "tel": "[telefone]", "cep": "[CEP]", "banco": "[dados bancários]", "pix": "[chave PIX]", "link": "[link]",
    "nome": "[nome]",
}

_CPF = re.compile(r"(?<![\d./-])\d{3}\.\d{3}\.\d{3}-\d{2}(?![\d-])|(?i:\bcpf\b[\s:nº°.#-]*)\d{11}\b")
_CPF_ROTULADO = re.compile(r"(?i)(\bcpf\b[\s:nº°.#-]*)(\d{3}\.?\d{3}\.?\d{3}-?\d{2})")
_CNPJ = re.compile(r"(?<![\d./-])\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}(?![\d-])")
_CNPJ_ROTULADO = re.compile(r"(?i)(\bcnpj\b[\s:nº°.#-]*)(\d{14}|\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2})")
_RG = re.compile(r"(?i)(\b(?:rg|identidade|cnh)\b[\s:nº°.#-]*)([\dXx.\-]{5,14})")
_DOC = re.compile(r"(?i)(\b(?:pis|pasep|nis|t[íi]tulo de eleitor|matr[íi]cula|cart[ãa]o sus)\b[\s:nº°.#-]*)([\d.\-/]{5,20})")
_EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
_TEL = re.compile(
    r"(?:\+?55[\s.-]?)?\(?\b\d{2}\)?[\s.-]?9?\d{4}[\s.-]\d{4}\b"  # (21) 99999-9999 / 21 3333-4444
    r"|(?i:\b(?:tel|telefone|fone|cel|celular|whats(?:app)?|zap)\b[\s:.-]*)[\d()\s.+-]{8,18}\d")
_CEP = re.compile(r"(?i)\bcep\b[\s:.-]*\d{5}-?\d{3}|\b\d{5}-\d{3}\b")
_BANCO = re.compile(r"(?i)\b(?:ag[êe]ncia|ag\.?)\s*:?\s*\d{3,5}(?:-[\dxX])?(?:\s*[/,;]?\s*(?:c/c|cc|conta(?:\s+corrente)?)\s*:?\s*[\d.\-xX]{3,15})?"
                    r"|\b(?:c/c|conta corrente)\s*:?\s*[\d.\-xX]{4,15}")
_PIX = re.compile(r"(?i)(\bchave\s+pix\b|\bpix\b)[\s:.-]+\S+")
_LINK = re.compile(r"https?://[^\s)>\]]+")
_LINKS_OK = re.compile(r"(?i)https?://([\w-]+\.)*(betha\.cloud|betha\.com\.br|gov\.br|tesouro\.(fazenda\.)?gov\.br|"
                       r"tce\.[a-z]{2}\.gov\.br|stn\.|siconfi)[^\s?]*$")
# saudações e assinaturas com nome de pessoa
_NOME = r"(?-i:[A-ZÁÉÍÓÚÂÊÔÃÕÇ][a-záéíóúâêôãõç]{2,}(?:\s+(?:d[aeo]s?\s+)?[A-ZÁÉÍÓÚÂÊÔÃÕÇ][a-záéíóúâêôãõç]{2,}){0,3})"
_SAUDACAO = re.compile(
    r"(?i)\b((?:ol[áa]|oi|bom dia|boa tarde|boa noite|prezad[oa]s?|car[oa]|sr\.?|sra\.?|senhora?|dona)[,!\s]+)(" + _NOME + ")")
_ASSINATURA = re.compile(
    r"(?i)((?:atenciosamente|att\.?|abra[çc]os?|obrigad[oa]|grat[oa]|cordialmente)[,.!]?[ \t]*\n+[ \t]*)(" + _NOME + ")"
    + r"(?=[ \t]*(?:\n|$))")
# palavras que começam com maiúscula mas não são nomes de pessoa (evita apagar "Bom dia Equipe")
_NAO_NOME = set("""equipe time pessoal todos todas prefeitura camara câmara municipio município fundo secretaria setor
suporte betha leonardo-teixeira contabilidade tesouraria cliente senhor senhora""".split())


def _sub_rotulado(rx: re.Pattern, etiqueta: str, texto: str) -> str:
    return rx.sub(lambda m: m.group(1) + etiqueta, texto)


def _troca_nomes(texto: str, nomes: list[str], etiqueta: str) -> str:
    for nome in sorted({n.strip() for n in nomes if n and len(n.strip()) >= 3}, key=len, reverse=True):
        partes = [p for p in re.split(r"\s+", nome) if len(p) >= 3 and p.lower() not in _NAO_NOME]
        if not partes:
            continue
        # o nome completo e cada parte com cara de nome (primeiro nome e sobrenomes)
        texto = re.sub(rf"\b{re.escape(nome)}\b", etiqueta, texto, flags=re.I)
        for p in partes:
            if p[0].isupper() or p.istitle() or p.isupper():
                texto = re.sub(rf"(?<![\w@]){re.escape(p)}(?![\w@])", etiqueta, texto, flags=re.I)
    return texto


def anonimizar(texto: str | None, nomes: list[str] | None = None, cliente: str = "[nome]") -> str:
    """Devolve o texto sem dados pessoais. `nomes`: pessoas conhecidas do caso (viram `cliente`)."""
    if not texto:
        return texto or ""
    t = str(texto)
    t = _sub_rotulado(_CPF_ROTULADO, ETIQUETAS["cpf"], t)
    t = _CPF.sub(ETIQUETAS["cpf"], t)
    t = _sub_rotulado(_CNPJ_ROTULADO, ETIQUETAS["cnpj"], t)
    t = _CNPJ.sub(ETIQUETAS["cnpj"], t)
    t = _sub_rotulado(_RG, ETIQUETAS["rg"], t)
    t = _sub_rotulado(_DOC, ETIQUETAS["doc"], t)
    t = _EMAIL.sub(ETIQUETAS["email"], t)
    t = _LINK.sub(lambda m: m.group(0) if _LINKS_OK.match(m.group(0)) else ETIQUETAS["link"], t)
    t = _PIX.sub(lambda m: m.group(1) + " " + ETIQUETAS["pix"], t)
    t = _BANCO.sub(ETIQUETAS["banco"], t)
    t = _CEP.sub(ETIQUETAS["cep"], t)
    t = _TEL.sub(lambda m: (re.match(r"(?i)\D*", m.group(0)).group(0) if re.match(r"(?i)[a-z]", m.group(0)) else "")
                 + ETIQUETAS["tel"], t)
    if nomes:
        t = _troca_nomes(t, nomes, cliente)

    def _saud(m):
        if m.group(2).split()[0].lower() in _NAO_NOME:
            return m.group(0)
        return m.group(1) + cliente
    t = _SAUDACAO.sub(_saud, t)
    t = _ASSINATURA.sub(lambda m: m.group(1) + ETIQUETAS["nome"], t)
    return t


def tem_dado_pessoal(texto: str | None) -> bool:
    return bool(texto) and anonimizar(texto) != texto

