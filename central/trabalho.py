"""Encaminhamento dos atendimentos: base de casos primeiro; senão, pacote JSON para o agente local (Claude Code)."""
from __future__ import annotations

import time
from datetime import datetime, timedelta

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from . import agentes, anexos, casos, central_ajuda, lgpd, regras, tempo_real, triagem
from .config import Config
from .modelos import Ajuste, Atendimento, Caso, Mensagem, Pacote, agora

PEGO_EXPIRA = timedelta(minutes=15)
PEGO_EXPIRA_ARTEFATO = timedelta(minutes=75)  # uma demanda no Studio leva de 10 a 60 min
ATIVOS_ARTEFATO = ("na_fila", "trabalhando")
PAUSA_PADRAO = timedelta(minutes=30)
_ultimo_contato = {"t": 0.0}


class ResultadoInvalido(ValueError):
    pass


def _ajuste(db: Session, chave: str, padrao=None):
    a = db.get(Ajuste, chave)
    return a.valor if a else padrao


def _gravar_ajuste(db: Session, chave: str, valor) -> None:
    a = db.get(Ajuste, chave)
    if a:
        a.valor = valor
    else:
        db.add(Ajuste(chave=chave, valor=valor))
    db.commit()


def _resumo(a: Atendimento) -> dict:
    return {"id": a.id, "titulo": a.titulo, "linha": a.linha, "numero": a.chave_externa, "origem": a.origem}


def montar_pacote(db: Session, a: Atendimento, tipo: str, pedido: str = "") -> dict:
    texto = casos.texto_do_problema(a)
    linha = a.linha if a.linha in agentes.LINHAS else "contabil"
    conversa = [{"autor": m.autor, "texto": m.texto, **({"anexos": anexos.absolutos(a.id, m.anexos)} if m.anexos else {})}
                for m in db.scalars(
        select(Mensagem).where(Mensagem.atendimento_id == a.id,
                                    or_(Mensagem.canal.is_(None), Mensagem.canal != "artefatos")).order_by(Mensagem.id))]
    return {
        "tipo": tipo,
        "atendimento": {"origem": a.origem, "numero": a.chave_externa, "linha": a.linha, "titulo": a.titulo,
                        "categoria": a.categoria, "prazo": a.prazo, "solicitante_entidade": a.entidade,
                        "descricao": a.descricao, "historico": (a.historico or [])[-40:], "anexos": []},
        "agente": agentes.perfil(linha),
        "casos_parecidos": casos.buscar_casos(db, texto, linha),
        "trechos_central_ajuda": central_ajuda.buscar_trechos(texto, linha),
        "pedido_do_usuario": pedido,
        "rascunho_anterior": a.rascunho if tipo in ("ajuste", "conversa") else "",
        "conversa": conversa,
        "pasta_anexos": anexos.pasta_se_existir(a.id),
        "contrato": agentes.contrato(tipo),
    }


def pedir(db: Session, a: Atendimento, tipo: str, pedido: str = "") -> Pacote:
    """Cria um pacote para o agente (novo, ajuste, conversa ou licao)."""
    p = Pacote(atendimento_id=a.id, tipo=tipo, conteudo={})
    db.add(p)
    db.flush()
    conteudo = montar_pacote(db, a, tipo, pedido)
    conteudo["pacote_id"] = p.id
    p.conteudo = conteudo
    if tipo in ("novo", "ajuste"):
        a.etapa = "trabalhando"
        a.progresso = ["Na fila do agente"]
    db.commit()
    tempo_real.avisar("atendimentos", _resumo(a))
    return p


def despachar(db: Session, a: Atendimento, cfg: Config, forcar: bool = False) -> str:
    if a.linha not in triagem.LINHAS_AUTOMATICAS and not forcar:
        return "ignorado"
    linha = a.linha if a.linha in agentes.LINHAS else "contabil"
    achados = casos.buscar_casos(db, casos.texto_do_problema(a), linha, n=1)
    if achados and achados[0]["nivel"] == "alta":
        caso = db.get(Caso, achados[0]["id"])
        a.rascunho = casos.rascunho_do_caso(caso, a)
        a.diagnostico = f"Caso já resolvido antes (#{caso.id}, confiança {round(caso.confianca * 100)}%): {caso.problema[:300]}"
        a.caso_usado_id, a.confianca, a.etapa = caso.id, "alta", "revisao"
        a.fontes, a.perguntas, a.rascunho_em = [{"tipo": "caso", "ref": str(caso.id)}], [], agora()
        db.commit()
        regras.ao_assumir(db, a, cfg)
        tempo_real.avisar("rascunho_pronto", _resumo(a))
        return "base"
    if achados:
        a.caso_usado_id = achados[0]["id"]
    pedir(db, a, "novo")
    regras.ao_assumir(db, a, cfg)
    return "agente"


def _pausado_ate(db: Session) -> datetime | None:
    v = _ajuste(db, "motor_pausado_ate")
    if not v:
        return None
    ate = datetime.fromisoformat(v)
    return ate if ate > agora() else None


def pegar(db: Session, fila: str = "") -> dict | None:
    """Entrega o próximo pacote. fila="artefatos" é a fila do agente de artefatos; a padrão nunca a entrega."""
    _ultimo_contato["t"] = time.time()
    if _pausado_ate(db):
        return None
    artefatos = fila == "artefatos"
    limite = agora() - (PEGO_EXPIRA_ARTEFATO if artefatos else PEGO_EXPIRA)
    q = select(Pacote).where(Pacote.estado.in_(("pendente", "pego")),
                             (Pacote.tipo == "artefato") if artefatos else (Pacote.tipo != "artefato"))
    for p in db.scalars(q.order_by(Pacote.criado_em)):
        pego_em = p.pego_em.replace(tzinfo=limite.tzinfo) if p.pego_em and p.pego_em.tzinfo is None else p.pego_em
        if p.estado == "pego" and pego_em and pego_em > limite:
            continue
        p.estado, p.pego_em = "pego", agora()
        a = db.get(Atendimento, p.atendimento_id)
        conteudo = dict(p.conteudo)
        if artefatos:
            conteudo["sessao"] = (a.artefato or {}).get("sessao", "") if a else ""
            if a:
                a.artefato = {**(a.artefato or {}), "estado": "trabalhando"}
        else:
            conteudo["sessao"] = a.sessao_claude if a else ""
        db.commit()
        if artefatos and a:
            tempo_real.avisar("atendimentos", _resumo(a))
        return conteudo
    return None


def _limpar_pedido(a: Atendimento, pedido: dict) -> dict:
    nomes = [n for n in [a.solicitante] + [h.get("autor") or "" for h in a.historico or []] if n]
    limpo = dict(pedido)
    limpo["titulo"] = lgpd.anonimizar(str(pedido.get("titulo") or ""), nomes)
    for campo in ("requisitos", "duvidas"):
        limpo[campo] = [lgpd.anonimizar(str(x), nomes) for x in pedido.get(campo) or []]
    return limpo


def pedir_artefato(db: Session, a: Atendimento, mensagem: str = "", pedido: dict | None = None,
                   anexos_msg: list[dict] | None = None) -> Pacote:
    """O clique "Enviar ao agente de artefatos" (com pedido) ou a resposta do técnico a uma pergunta (mensagem)."""
    art = dict(a.artefato or {})
    if pedido is not None:
        art["pedido"] = _limpar_pedido(a, pedido)
    if not art.get("pedido"):
        raise ValueError("Sem pedido de artefato.")
    if art.get("estado") in ATIVOS_ARTEFATO:
        raise ValueError("O agente de artefatos já está trabalhando neste atendimento.")
    if mensagem or anexos_msg:
        db.add(Mensagem(atendimento_id=a.id, autor="voce", canal="artefatos", texto=mensagem,
                        anexos=anexos_msg or []))
    p = Pacote(atendimento_id=a.id, tipo="artefato", conteudo={})
    db.add(p)
    db.flush()
    p.conteudo = {
        "tipo": "artefato", "pacote_id": p.id, "pedido": art["pedido"], "mensagem_do_tecnico": mensagem,
        "ticket": {"origem": a.origem, "numero": a.chave_externa, "titulo": a.titulo, "entidade": a.entidade},
        "anexos": anexos.absolutos(a.id, anexos_msg), "pasta_anexos": anexos.pasta_se_existir(a.id),
        "agente": agentes.perfil_artefatos(), "contrato": agentes.contrato("artefato"),
    }
    art["estado"] = "na_fila"
    a.artefato = art
    a.progresso = [*(a.progresso or []), "Pedido na fila do agente de artefatos"][-20:]
    db.commit()
    tempo_real.avisar("atendimentos", _resumo(a))
    return p


def andamento(db: Session, pacote_id: str, passo: str) -> None:
    p = db.get(Pacote, pacote_id)
    a = db.get(Atendimento, p.atendimento_id) if p else None
    if a:
        a.progresso = [*(a.progresso or []), passo[:200]][-20:]
        db.commit()
        tempo_real.avisar("andamento", {"id": a.id, "passo": passo[:200]})


def receber_resultado(db: Session, dados: dict) -> None:
    p = db.get(Pacote, str(dados.get("pacote_id") or ""))
    if p is None:
        raise ResultadoInvalido("pacote_id desconhecido")
    a = db.get(Atendimento, p.atendimento_id)
    erro = dados.get("erro")
    if erro == "limite":
        p.estado, p.pego_em = "pendente", None
        if a and p.tipo == "artefato":
            a.artefato = {**(a.artefato or {}), "estado": "na_fila"}
        ate = dados.get("ate")
        _gravar_ajuste(db, "motor_pausado_ate", (datetime.fromisoformat(ate) if ate else agora() + PAUSA_PADRAO)
                       .isoformat())
        tempo_real.avisar("motor", estado_motor(db))
        return
    if erro:
        p.estado, p.feito_em, p.resultado = "erro", agora(), {"erro": str(erro)[:500]}
        if a and p.tipo == "artefato":
            a.artefato = {**(a.artefato or {}), "estado": "erro", "mensagem": str(erro)[:500]}
            db.add(Mensagem(atendimento_id=a.id, autor="artefatos", canal="artefatos",
                            texto=f"Não consegui continuar: {str(erro)[:400]}"))
        if a and p.tipo == "conversa":  # o pedido no chat não pode sumir em silêncio
            db.add(Mensagem(atendimento_id=a.id, autor="agente",
                            texto=f"Não consegui responder: {str(erro)[:400]} Mande o pedido de novo."))
        if a and p.tipo in ("novo", "ajuste"):
            a.etapa = "revisao"
            a.diagnostico = f"Não consegui preparar o rascunho: {str(erro)[:400]}"
            a.confianca, a.rascunho_em = "baixa", agora()
        db.commit()
        if a:
            tempo_real.avisar("rascunho_pronto", _resumo(a))
        return
    resultado = dados.get("resultado")
    problemas = agentes.validar(p.tipo, resultado)
    if problemas:
        raise ResultadoInvalido("; ".join(problemas)[:800])
    p.estado, p.feito_em, p.resultado = "feito", agora(), resultado
    if dados.get("sessao") and a and p.tipo != "artefato":
        a.sessao_claude = str(dados["sessao"])[:80]
    if a and p.tipo in ("novo", "ajuste"):
        a.diagnostico, a.rascunho = resultado["diagnostico"], resultado["resposta_cliente"]
        a.confianca, a.fontes = resultado["confianca"], resultado["fontes"]
        a.perguntas, a.etapa, a.rascunho_em = resultado["perguntas_para_voce"], "revisao", agora()
        a.progresso = [*(a.progresso or []), "Rascunho pronto"][-20:]
        if resultado.get("pedido_artefato") and (a.artefato or {}).get("estado") not in ATIVOS_ARTEFATO:
            a.artefato = {**(a.artefato or {}), "pedido": _limpar_pedido(a, resultado["pedido_artefato"]),
                          "estado": "sugerido"}
    elif a and p.tipo == "artefato":
        sit = resultado["situacao"]
        a.artefato = {**(a.artefato or {}), "estado": sit, "sessao": str(dados.get("sessao") or "")[:80],
                      **{k: resultado[k] for k in ("mensagem", "branch", "pr_url", "artefatos", "conferencia")}}
        texto = resultado["mensagem"]
        if resultado["perguntas"]:
            texto += "\n\n" + "\n".join(f"• {q}" for q in resultado["perguntas"])
        if resultado["pr_url"]:
            texto += f"\n\nPR: {resultado['pr_url']}"
        db.add(Mensagem(atendimento_id=a.id, autor="artefatos", canal="artefatos", texto=texto))
        a.progresso = [*(a.progresso or []), {"pergunta": "Agente de artefatos perguntou",
                                              "concluido": "Artefato entregue",
                                              "erro": "Agente de artefatos parou com erro"}[sit]][-20:]
    elif a and p.tipo == "conversa":
        db.add(Mensagem(atendimento_id=a.id, autor="agente", texto=resultado["resposta"],
                        alterou_resposta=bool(resultado.get("resposta_cliente"))))
        if resultado.get("resposta_cliente"):
            a.rascunho, a.etapa = resultado["resposta_cliente"], "revisao"
    elif p.tipo == "licao":
        nomes = [n for n in ([a.solicitante] + [h.get("autor") or "" for h in a.historico or []] if a else []) if n]
        db.add(Caso(linha=resultado["linha"], problema=lgpd.anonimizar(resultado["problema"], nomes),
                    solucao=lgpd.anonimizar(resultado["solucao"], nomes),
                    origem="licao", confianca=0.5, atendimento_ref=f"{a.origem}:{a.chave_externa}" if a else ""))
    db.commit()
    if a:
        tempo_real.avisar("rascunho_pronto" if p.tipo in ("novo", "ajuste")
                          else "artefato" if p.tipo == "artefato" else "atendimentos", _resumo(a))


def estado_motor(db: Session) -> dict:
    ate = _pausado_ate(db)
    pendentes = db.query(Pacote).filter(Pacote.estado.in_(("pendente", "pego"))).count()
    return {"pausado_ate": ate.isoformat() if ate else None, "pendentes": pendentes,
            "conectado": time.time() - _ultimo_contato["t"] < 60, "ultimo_contato": _ultimo_contato["t"]}
