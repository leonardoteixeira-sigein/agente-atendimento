"""Movidesk: o formato das respostas que a própria tela usa (/Ticket/Json, /Ticket/JsonGetData).

Adaptado do projeto antigo (movidesk.py e ferramentas.acoes_lista). Quem faz a chamada é a extensão do Chrome.
"""
from __future__ import annotations

import html
import json
import re
from datetime import datetime
from zoneinfo import ZoneInfo

from .texto import normalizar as _norm

FUSO_BR = ZoneInfo("America/Sao_Paulo")


class FalhaMovidesk(Exception):
    pass


class SessaoExpirada(FalhaMovidesk):
    pass


def verificar_resposta(status: int, texto: str) -> None:
    """Redirecionamento, 401/403 ou a página de login = sessão expirada. Outro erro HTTP = FalhaMovidesk."""
    if status == 0:
        raise FalhaMovidesk(f"Sem resposta do Movidesk: {(texto or 'a extensão não conseguiu fazer o pedido')[:200]}")
    if status in (301, 302, 303, 307, 308, 401, 403):
        raise SessaoExpirada(f"O Movidesk recusou a sessão (HTTP {status}). Entre de novo no Movidesk.")
    if status in (429, 503):
        raise FalhaMovidesk(f"O Movidesk está sobrecarregado (HTTP {status}); tento de novo depois.")
    if status >= 400:
        raise FalhaMovidesk(f"O Movidesk respondeu com erro HTTP {status}.")
    if "/Account/Login" in (texto or "")[:20000] and (texto or "").lstrip().startswith("<"):
        raise SessaoExpirada("O Movidesk mostrou a tela de login. Entre de novo no Movidesk.")


def extrair_json(texto: str) -> dict:
    """A resposta vem como '( {...} )' ou 'callback({...})'. Pega do primeiro '{' ao último '}'."""
    t = (texto or "").strip()
    if t.startswith("<"):
        raise SessaoExpirada("O Movidesk respondeu com uma página, não com dados (sessão expirada?).")
    ini, fim = t.find("{"), t.rfind("}")
    if ini < 0 or fim < ini:
        raise FalhaMovidesk("Resposta do Movidesk em formato inesperado.")
    try:
        return json.loads(t[ini:fim + 1])
    except json.JSONDecodeError as e:
        raise FalhaMovidesk(f"Não foi possível ler a resposta do Movidesk: {e}") from e


def converter_prazo(texto: str | None) -> str:
    """'23/10/2026 18:00' (Brasília) -> '2026-10-23T18:00:00-03:00'."""
    if not texto:
        return ""
    for formato in ("%d/%m/%Y %H:%M", "%d/%m/%Y %H:%M:%S", "%d/%m/%Y"):
        try:
            return datetime.strptime(str(texto).strip(), formato).replace(tzinfo=FUSO_BR).isoformat()
        except ValueError:
            continue
    return ""


def _limpo(valor) -> str:
    return re.sub(r"\s+", " ", html.unescape(str(valor or ""))).strip()


def normalizar(item: dict, fila: str) -> dict:
    clientes = item.get("Clients") or []
    if clientes and isinstance(clientes[0], dict):
        c = clientes[0]
        nome, org = _limpo(c.get("name")), _limpo(c.get("path"))
        solicitante = f"{nome} — {org}" if org and org != nome else nome
        entidade = org
    else:
        solicitante = _limpo((item.get("ClientFull") or "").split(",")[0]) or _limpo(item.get("CreatedBy"))
        entidade = solicitante
    urg = item.get("Urgency") or {}
    dono = item.get("Owner") or {}
    descricao = html.unescape(str(item.get("TicketDescription") or "")).strip()
    return {
        "numero": str(item.get("Number") or item.get("HiddenNumber") or "").strip(),
        "movidesk_id": str(item.get("Id") or ""),
        "titulo": _limpo(item.get("Subject")) or "(sem assunto)",
        "descricao": re.sub(r"\n{3,}", "\n\n", descricao)[:4000],
        "solicitante": solicitante[:200],
        "entidade": entidade[:200],
        "categoria": _limpo(item.get("Category"))[:100],
        "urgencia": _limpo(urg.get("text") if isinstance(urg, dict) else urg)[:60],
        "prazo": converter_prazo(item.get("SlaSolutionDate")),
        "status": _limpo(item.get("Status"))[:60],
        "responsavel": _limpo(dono.get("name") if isinstance(dono, dict) else "")[:100],
        "fila": fila,
        "filas": [fila],
        "ultima_acao_data": str(item.get("LastActionDate") or "").strip()[:40],
    }


def juntar_filas(por_fila: list[tuple[str, list[dict]]]) -> list[dict]:
    """[(nome_fila, itens brutos)] -> tickets únicos; a fila principal é a última em que o ticket aparece."""
    por_numero: dict[str, dict] = {}
    for nome, itens in por_fila:
        for item in itens:
            t = normalizar(item, nome)
            if not t["numero"]:
                continue
            if t["numero"] in por_numero:
                if nome not in por_numero[t["numero"]]["filas"]:
                    por_numero[t["numero"]]["filas"].append(nome)
                por_numero[t["numero"]]["fila"] = nome
            else:
                por_numero[t["numero"]] = t
    return list(por_numero.values())


def ler_janelas(texto: str) -> list[tuple[int, int]]:
    janelas = []
    for parte in (texto or "").split(","):
        if "-" in parte:
            a, b = parte.split("-", 1)
            try:
                ha, ma = (int(x) for x in a.strip().split(":"))
                hb, mb = (int(x) for x in b.strip().split(":"))
                janelas.append((ha * 60 + ma, hb * 60 + mb))
            except ValueError:
                continue
    return janelas


def ler_dias(texto: str) -> set[int]:
    dias = set()
    for parte in (texto or "").split(","):
        parte = parte.strip()
        if "-" in parte:
            a, b = parte.split("-", 1)
            if a.strip().isdigit() and b.strip().isdigit():
                dias.update(range(int(a), int(b) + 1))
        elif parte.isdigit():
            dias.add(int(parte))
    return dias


def no_horario(agora: datetime, horario: str, dias: str) -> bool:
    local = agora.astimezone(FUSO_BR)
    if local.isoweekday() not in ler_dias(dias):
        return False
    minuto = local.hour * 60 + local.minute
    return any(a <= minuto < b for a, b in ler_janelas(horario))


def link_ticket(base: str, numero: str) -> str:
    return f"{base.rstrip('/')}/Ticket/Edit/{numero}"


# ---------- histórico (JsonGetData) ----------

def _primeiro(d: dict, *chaves, padrao=""):
    for c in chaves:
        v = d.get(c)
        if isinstance(v, dict):
            v = v.get("name") or v.get("businessName") or v.get("text") or ""
        if v not in (None, "", [], {}):
            return v
    return padrao


def html_para_texto(pagina: str) -> str:
    pagina = re.sub(r"(?is)<(script|style|noscript|svg|nav|footer|header)[^>]*>.*?</\1>", " ", pagina)
    pagina = re.sub(r"(?i)<br\s*/?>|</(p|div|li|h[1-6]|tr)>", "\n", pagina)
    texto = html.unescape(re.sub(r"<[^>]+>", " ", pagina))
    texto = re.sub(r"[ \t\r\f\v]+", " ", texto)
    return re.sub(r"\n\s*\n+", "\n\n", texto).strip()


def acoes_lista(dados: dict, atendentes: set[str]) -> list[dict]:
    """Histórico do ticket no formato da Central. Ação interna = 'interna'; pública de quem atende = 'atendente';
    pública de outra pessoa = 'cliente'."""
    acoes = dados.get("actions") or dados.get("Actions") or {}
    lista = acoes.get("result") if isinstance(acoes, dict) else acoes
    conhecidos = {_norm(n).strip() for n in atendentes if n}
    saida = []
    for a in [x for x in (lista or []) if isinstance(x, dict)]:
        numero = _primeiro(a, "number", "Number", "id", padrao=0)
        autor = str(_primeiro(a, "createdBy", "CreatedBy", "person", "author", "agent", padrao="?"))
        data = str(_primeiro(a, "createdDateString", "createdDate", "CreatedDate", "date", padrao=""))
        tipo_bruto = _primeiro(a, "type", "Type", "typeDescription", "actionTypeDescription", padrao="")
        interna = tipo_bruto in (1, "1") or "intern" in _norm(str(tipo_bruto))
        bruto = str(_primeiro(a, "content", "Content", "htmlContent", "htmlDescription", "description",
                              "Description", "text", padrao="") or "")
        texto = html_para_texto(bruto) if bruto else ""
        if interna:
            tipo = "interna"
        elif _norm(autor).strip() in conhecidos:
            tipo = "atendente"
        else:
            tipo = "cliente"
        try:
            numero = int(numero)
        except (TypeError, ValueError):
            numero = 0
        saida.append({"id": str(numero), "numero": numero, "data": data[:40], "autor": autor[:120], "tipo": tipo,
                      "texto": texto[:12000]})
    saida.sort(key=lambda x: x["numero"])
    return saida
