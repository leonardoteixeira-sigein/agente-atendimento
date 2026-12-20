"""Ações no Movidesk: aplicar macro, mudar status e responder ao cliente.

Sem API oficial, cada ação repete o que a tela do Movidesk faz (mapeado no projeto antigo, ticket de teste 71210):
- página do ticket (/Ticket/Edit/<número>) -> token de segurança, id interno e data da última alteração;
- macro:    /Ticket/GetMacroActions e /Ticket/ApplyMacro;
- status:   /Ticket/JsonUpdateTicket com StatusAndJustification;
- resposta: /Ticket/JsonSaveAction (ActionType 2 = pública) e, em seguida, o status.
A chamada em si é feita pela extensão do Chrome (ver ponte.py).
"""
from __future__ import annotations

import base64
import html
import json
import re
import urllib.parse
from typing import Callable

from sqlalchemy.orm import Session

from . import movidesk, ponte
from .config import Config
from .modelos import AcaoMovidesk, Atendimento, agora
from .texto import normalizar

ACAO_PUBLICA, ACAO_INTERNA = "2", "1"
PALAVRAS_IGNORADAS = {"o", "a", "e", "de", "da", "do", "para", "pra", "em"}


class FalhaAcao(Exception):
    pass


def codificar(texto: str) -> str:
    """Igual a btoa(encodeURIComponent(texto)) no navegador."""
    return base64.b64encode(urllib.parse.quote(texto, safe="-_.!~*'()").encode("ascii")).decode("ascii")


def texto_para_html(texto: str) -> str:
    paragrafos = [p for p in re.split(r"\n\s*\n", (texto or "").strip()) if p.strip()]
    return "".join("<p>" + html.escape(p.strip()).replace("\n", "<br>") + "</p>" for p in paragrafos) or "<p></p>"


def _valor_input(pagina: str, nome: str) -> str:
    for tag in re.findall(r"<input\b[^>]*>", pagina, flags=re.I):
        if re.search(rf'\bname=["\']{re.escape(nome)}["\']', tag):
            m = re.search(r'\bvalue=["\']([^"\']*)["\']', tag)
            return html.unescape(m.group(1)) if m else ""
    return ""


def ler_pagina(pagina: str) -> dict:
    if re.search(r'(?i)action=["\'][^"\']*Account/Login|name=["\']Password["\']', pagina):
        raise movidesk.SessaoExpirada("A sessão do Movidesk expirou (a página voltou para o login).")
    dados = {"token": _valor_input(pagina, "__RequestVerificationToken"), "id": _valor_input(pagina, "Id"),
             "ultima": _valor_input(pagina, "LastUpdate"), "assunto": _valor_input(pagina, "SendEmailSubject")}
    if not dados["token"] or not dados["id"]:
        raise FalhaAcao("Não encontrei os dados do ticket na página do Movidesk (sessão expirada?).")
    return dados


def nome_bate(configurado: str, do_movidesk: str) -> bool:
    def chave(s):
        return {p for p in re.findall(r"[a-z0-9]+", normalizar(s)) if p not in PALAVRAS_IGNORADAS}
    return chave(configurado) == chave(do_movidesk)


def separar_status(status_id: str) -> tuple[str, str]:
    """'81611,60323,2' -> ('81611', '60323'); '235758,0,1' -> ('235758', '')."""
    partes = (status_id or "").split(",")
    if len(partes) < 2 or not partes[0].isdigit():
        raise FalhaAcao(f"Identificador de status inválido: {status_id!r}")
    return partes[0], ("" if partes[1] in ("", "0") else partes[1])


def _json(texto: str):
    t = (texto or "").strip()
    if t.startswith("<"):
        raise movidesk.SessaoExpirada("O Movidesk respondeu com uma página em vez de dados (sessão expirada?).")
    inicios = [i for i in (t.find("{"), t.find("[")) if i >= 0]
    if not inicios:
        raise FalhaAcao("Resposta do Movidesk em formato inesperado.")
    return json.loads(t[min(inicios):max(t.rfind("}"), t.rfind("]")) + 1])


def _exigir_salvo(resposta, o_que: str) -> None:
    if not isinstance(resposta, dict) or not resposta.get("saved"):
        detalhe = str(resposta.get("message") or resposta.get("errorMessage") or "")[:200] \
            if isinstance(resposta, dict) else ""
        raise FalhaAcao(f"O Movidesk não salvou ({o_que}). {detalhe}".strip())


def verificar(resposta: dict) -> str:
    """Resposta da ponte -> texto; levanta SessaoExpirada/FalhaMovidesk conforme o HTTP."""
    movidesk.verificar_resposta(int(resposta.get("status") or 0), resposta.get("texto") or "")
    return resposta.get("texto") or ""


def transporte_pela_ponte(p: ponte.Ponte) -> Callable:
    def _t(metodo: str, caminho: str, dados=None) -> str:
        try:
            return verificar(p.requisitar(metodo, caminho, dados, timeout=60 if metodo == "GET" else 120))
        except movidesk.SessaoExpirada:
            p.sessao_expirada = True
            raise
        except ponte.PonteFalhou as e:
            if metodo != "GET":
                raise FalhaAcao("Resultado incerto: a extensão não confirmou a gravação. Confira no Movidesk "
                                "antes de tentar de novo.") from e
            raise
    return _t


class Movidesk:
    def __init__(self, transporte: Callable):
        self.transporte = transporte

    def pagina(self, numero: str) -> dict:
        return ler_pagina(self.transporte("GET", f"/Ticket/Edit/{urllib.parse.quote(str(numero))}"))

    def dados(self, ticket_id: str) -> dict:
        q = urllib.parse.urlencode({
            "ticketId": ticket_id, "currentTicketId": ticket_id, "getMain": "", "getTicketOrigin": "false",
            "showFullHistory": "false", "showInternalMessageHistory": "true", "showPublicActionHistory": "true",
            "showInternalActionHistory": "true", "relationshipType": "",
        })
        return _json(self.transporte("GET", f"/Ticket/JsonGetData?{q}"))

    def fila(self, visao_id: str, pagina: int, limite: int = 50) -> dict:
        caminho = (f"/Ticket/Json?Start={pagina * limite}&Limit={limite}&ViewTicketId={visao_id}"
                   f"&QueryEmailsWithErrors=False")
        return movidesk.extrair_json(self.transporte("GET", caminho))

    def macros(self) -> list[dict]:
        todas, pagina = [], 1
        while pagina <= 10:
            q = urllib.parse.urlencode({"q": "", "pageLimit": 100, "page": pagina})
            j = _json(self.transporte("GET", f"/Ticket/JsonGetMacros?{q}"))
            lote = j.get("results") or []
            todas.extend(lote)
            if (not j.get("more") and not (j.get("pagination") or {}).get("more")) or not lote:
                break
            pagina += 1
        return todas

    def id_da_macro(self, nome: str) -> str:
        for m in self.macros():
            if nome_bate(nome, str(m.get("text", ""))):
                return str(m["id"])
        raise FalhaAcao(f"Não encontrei a macro “{nome}” no Movidesk.")

    def aplicar_macro(self, numero: str, nome: str, enviar_saudacao: bool = False) -> tuple[str, list[str]]:
        """Aplica a macro; devolve (saudação, tags). Com enviar_saudacao, também publica a saudação."""
        macro_id = self.id_da_macro(nome)
        pg = self.pagina(numero)
        acoes = _json(self.transporte("POST", "/Ticket/GetMacroActions", [
            ("Id", pg["id"]), ("__RequestVerificationToken", pg["token"]), ("MacroId", macro_id)]))
        dados = [("__RequestVerificationToken", pg["token"]), ("Id", pg["id"]),
                 ("LastUpdatDateTime", pg["ultima"]), ("MacroId", macro_id)]
        campos, saudacao, tags = [], "", []
        for a in acoes if isinstance(acoes, list) else []:
            tipo = (a.get("action") or {}).get("id")
            valor = a.get("value") or {}
            if tipo == 6 and valor.get("id"):  # alterar responsável
                dados.append(("OwnerId", str(valor["id"])))
                campos.append("OwnerId")
            elif tipo == 2 and valor.get("id"):  # alterar status
                dados.append(("StatusAndJustification", str(valor["id"])))
                campos.append("StatusAndJustification")
            elif tipo == 12:  # descrição da ação (a saudação)
                saudacao = str(valor.get("description") or "")
            elif tipo == 44:  # tags
                tags += [str(x.get("text") or x) for x in
                         (valor if isinstance(valor, list) else valor.get("tags") or []) if x]
        dados += [("BindFields[]", c) for c in campos]
        _exigir_salvo(_json(self.transporte("POST", "/Ticket/ApplyMacro", dados)), f"macro “{nome}”")
        if enviar_saudacao and saudacao.strip():
            self.adicionar_acao(numero, saudacao, publica=True, ja_em_html=True, tags=tags)
        return saudacao, tags

    def mudar_status(self, numero: str, status_id: str) -> None:
        separar_status(status_id)
        pg = self.pagina(numero)
        dados = [("__RequestVerificationToken", pg["token"]), ("ticketId", pg["id"]),
                 ("fieldToUpdate", "StatusAndJustification"), ("value", codificar(status_id)), ("remove", "false"),
                 ("lastUpdate", pg["ultima"]), ("checkApproval", "true"), ("checkAccess", "true"),
                 ("customFieldValue", ""), ("newExecutionSequence", ""), ("actionId", ""), ("encoded", "true")]
        _exigir_salvo(_json(self.transporte("POST", "/Ticket/JsonUpdateTicket", dados)), "status")

    def adicionar_acao(self, numero: str, mensagem: str, *, publica: bool, ja_em_html: bool = False,
                       tags: list[str] | None = None) -> None:
        pg = self.pagina(numero)
        d = self.dados(pg["id"])
        acoes = d.get("actions") or {}
        lista = acoes.get("result") if isinstance(acoes, dict) else acoes
        numeros = [int(a.get("number") or 0) for a in (lista or []) if isinstance(a, dict)]
        dados = [
            ("__RequestVerificationToken", pg["token"]), ("TicketId", pg["id"]), ("Id", "0"),
            ("Number", str(max(numeros, default=0) + 1)), ("ActionType", ACAO_PUBLICA if publica else ACAO_INTERNA),
            ("Description", codificar(mensagem if ja_em_html else texto_para_html(mensagem))),
            ("ReopenTicket", "false"), ("TicketStatusId", ""), ("TicketJustificationId", ""),
            ("CurrentUserAsOwner", "false"), ("SendEmailFromId", ""), ("SendEmailTo", ""), ("SendEmailCc", ""),
            ("SendEmailCco", ""), ("SendEmailSubject", codificar(pg["assunto"])), ("Tags", ",".join(tags or [])),
            ("IsHsm", "false"), ("NotSendMessageToWhatsapp", "false"), ("TicketViewModelLastUpdate", pg["ultima"]),
            ("ExistingRulesId", ""), ("Encoded", "true"),
        ]
        _exigir_salvo(_json(self.transporte("POST", "/Ticket/JsonSaveAction", dados)),
                      "resposta ao cliente" if publica else "nota interna")


def _passo(db: Session, acao: AcaoMovidesk, **feito) -> None:
    """Grava na hora o passo concluído, para uma nova tentativa não repetir o que já foi ao Movidesk."""
    acao.parametros = {**(acao.parametros or {}), **feito}
    db.commit()


def executar(db: Session, acao: AcaoMovidesk, md: Movidesk, cfg: Config) -> None:
    """Executa uma ação pendente, passo a passo. Erro fica na ação e no atendimento; a etapa não muda.
    Uma nova tentativa (rota /api/acoes/<id>/tentar) retoma do passo que falhou."""
    a = db.get(Atendimento, acao.atendimento_id)
    if a is None:
        acao.estado, acao.erro = "erro", "Atendimento não existe mais."
        db.commit()
        return
    p = acao.parametros or {}
    try:
        if acao.tipo in ("macro_iniciar", "macro_encaminhar"):
            nome = cfg.macro_iniciar if acao.tipo == "macro_iniciar" else cfg.macro_encaminhar
            if not a.macro_aplicada:
                saudacao, tags = md.aplicar_macro(a.chave_externa, nome, enviar_saudacao=False)
                a.macro_aplicada, a.assumido = True, True
                _passo(db, acao, saudacao=saudacao, tags=tags)
                p = acao.parametros
            if cfg.enviar_saudacao and (p.get("saudacao") or "").strip() and not p.get("saudacao_ok"):
                md.adicionar_acao(a.chave_externa, p["saudacao"], publica=True, ja_em_html=True, tags=p.get("tags"))
                _passo(db, acao, saudacao_ok=True)
            if acao.tipo == "macro_iniciar":
                md.mudar_status(a.chave_externa, cfg.status_ids["atendimento"])
                a.status_externo = cfg.status_nomes["atendimento"]
            else:
                a.status_externo = cfg.status_nomes["fila"]
        elif acao.tipo == "status":
            md.mudar_status(a.chave_externa, cfg.status_ids[p["status"]])
            a.status_externo = cfg.status_nomes[p["status"]]
        elif acao.tipo == "responder":
            if not p.get("resposta_ok"):
                md.adicionar_acao(a.chave_externa, p["texto"], publica=True)
                _passo(db, acao, resposta_ok=True)
            try:
                md.mudar_status(a.chave_externa, cfg.status_ids["aguardando"])
                a.status_externo = cfg.status_nomes["aguardando"]
            except Exception as e:
                raise FalhaAcao(f"A resposta foi enviada, mas o status não mudou para “Aguardando cliente”. "
                                f"“Tentar de novo” só muda o status. ({e})")
        acao.estado, acao.feito_em, acao.erro = "feito", agora(), ""
        a.erro_acao = ""
    except movidesk.SessaoExpirada as e:
        acao.estado, acao.erro = "erro", str(e)
        a.erro_acao = f"Sessão do Movidesk expirada: entre de novo no Movidesk e use “Tentar de novo”. ({e})"
    except Exception as e:  # noqa: BLE001  (qualquer falha vira aviso no atendimento)
        acao.estado, acao.erro = "erro", str(e)
        a.erro_acao = str(e)
    db.commit()
