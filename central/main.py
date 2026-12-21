"""Servidor da Central de Atendimentos."""
from __future__ import annotations

import hmac
import os
from contextlib import asynccontextmanager
from urllib.parse import urlsplit
from datetime import timedelta
from pathlib import Path

from fastapi import Depends, FastAPI, Header, HTTPException, Request, WebSocket
from fastapi.responses import FileResponse, JSONResponse
from starlette.middleware.trustedhost import TrustedHostMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from . import agentes, ajustes, anexos, banco, casos, coleta, config, lgpd, movidesk, ponte, regras, tempo_real, trabalho
from .modelos import AcaoMovidesk, Atendimento, Caso, Mensagem, agora
from .triagem import LINHAS, NOMES

VERSAO = "0.1"
ESTATICOS = config.RAIZ / "static"


@asynccontextmanager
async def ciclo_de_vida(app: FastAPI):
    if banco.engine is None:
        banco.usar_banco()
    banco.criar_tabelas()
    config.chave()
    from . import monitor
    monitor.iniciar_se_preciso()
    yield
    monitor.parar()


app = FastAPI(title="Central de Atendimentos", version=VERSAO, lifespan=ciclo_de_vida)

# Só a própria máquina: Host local (contra DNS rebinding) e nenhuma alteração pedida por outro site.
HOSTS_LOCAIS = ["127.0.0.1", "localhost"] + (["testserver"] if os.environ.get("CENTRAL_SEM_ENV") else [])


def origem_permitida(origem: str | None) -> bool:
    if not origem:
        return True
    if origem.startswith("chrome-extension://"):
        return True
    partes = urlsplit(origem)
    return partes.scheme in ("http", "https") and partes.hostname in ("127.0.0.1", "localhost")


@app.middleware("http")
async def so_desta_maquina(request: Request, chamar_proximo):
    if request.method in ("POST", "PUT", "PATCH", "DELETE") and not origem_permitida(request.headers.get("origin")):
        return JSONResponse({"detail": "Pedido de outro site recusado."}, status_code=403)
    return await chamar_proximo(request)


app.add_middleware(TrustedHostMiddleware, allowed_hosts=HOSTS_LOCAIS)


def sessao():
    s = banco.SessionLocal()
    try:
        yield s
    finally:
        s.close()


def exigir_chave(authorization: str = Header(default="")) -> None:
    recebida = authorization.removeprefix("Bearer ").strip()
    if not recebida or not hmac.compare_digest(recebida, config.chave()):
        raise HTTPException(401, "Chave da Central ausente ou errada.")


def _obter(db: Session, aid: str) -> Atendimento:
    a = db.get(Atendimento, aid)
    if a is None or a.removido:
        raise HTTPException(404, "Atendimento não encontrado.")
    return a


def _mudou(a: Atendimento) -> None:
    tempo_real.avisar("atendimentos", {"id": a.id, "etapa": a.etapa})


def _resumo(a: Atendimento) -> dict:
    return {"id": a.id, "origem": a.origem, "numero": a.chave_externa, "titulo": a.titulo, "linha": a.linha,
            "linha_nome": NOMES.get(a.linha, a.linha), "etapa": a.etapa, "prazo": a.prazo,
            "solicitante": a.solicitante, "entidade": a.entidade, "confianca": a.confianca,
            "cliente_respondeu": a.cliente_respondeu, "saiu_da_fila": a.saiu_da_fila, "erro_acao": a.erro_acao,
            "passo": (a.progresso or [""])[-1] if a.progresso else "", "dificuldade": a.dificuldade,
            "urgencia": a.urgencia, "base": bool(a.fontes and a.fontes[0].get("tipo") == "caso"),
            "criado_em": a.criado_em, "concluido_em": a.concluido_em, "rascunho_em": a.rascunho_em}


def _link(a: Atendimento) -> str:
    if a.origem == "movidesk":
        return movidesk.link_ticket(config.carregar().movidesk_url, a.chave_externa)
    return "https://chatbootv2.bootcomp.com.br"


# ---------- estado ----------

@app.get("/api/status")
def status(db: Session = Depends(sessao)) -> dict:
    from . import monitor
    return {"versao": VERSAO, "movidesk": {**ponte.movidesk.estado(), **monitor.estado()},
            "bootcomp": dict(ponte.bootcomp_estado), "motor": trabalho.estado_motor(db)}


@app.post("/api/verificar-agora")
def verificar_agora() -> dict:
    from . import monitor
    monitor.verificar_agora()
    return {"ok": True}


# ---------- atendimentos ----------

@app.get("/api/atendimentos")
def listar(origem: str = "", linha: str = "", db: Session = Depends(sessao)) -> list[dict]:
    limite = agora() - timedelta(days=1)
    q = select(Atendimento).where(Atendimento.removido.is_(False), or_(
        Atendimento.etapa != "concluido", Atendimento.concluido_em.is_(None), Atendimento.concluido_em >= limite))
    if origem:
        q = q.where(Atendimento.origem == origem)
    if linha:
        q = q.where(Atendimento.linha == linha)
    return [_resumo(a) for a in db.scalars(q.order_by(Atendimento.criado_em.desc()))]


@app.get("/api/atendimentos/{aid}")
def detalhe(aid: str, db: Session = Depends(sessao)) -> dict:
    a = _obter(db, aid)
    msgs = db.scalars(select(Mensagem).where(Mensagem.atendimento_id == aid).order_by(Mensagem.id))
    acao_erro = db.scalar(select(AcaoMovidesk.id).where(AcaoMovidesk.atendimento_id == aid,
                                                        AcaoMovidesk.estado == "erro")
                          .order_by(AcaoMovidesk.id.desc()).limit(1))
    return {**_resumo(a), "descricao": a.descricao, "historico": a.historico or [], "diagnostico": a.diagnostico,
            "rascunho": a.rascunho, "fontes": a.fontes or [], "perguntas": a.perguntas or [],
            "categoria": a.categoria, "fila": a.fila, "status_externo": a.status_externo,
            "responsavel_externo": a.responsavel_externo, "texto_enviado": a.texto_enviado,
            "progresso": a.progresso or [], "caso_usado_id": a.caso_usado_id, "link": _link(a),
            "acao_com_erro": acao_erro, "artefato": a.artefato or {},
            "mensagens": [{"autor": m.autor, "canal": m.canal or "linha", "texto": m.texto, "criado_em": m.criado_em,
                           "anexos": m.anexos or [], "alterou_resposta": bool(m.alterou_resposta)}
                          for m in msgs]}


def _texto(dados: dict, campo: str = "texto") -> str:
    t = str(dados.get(campo) or "").strip()
    if not t:
        raise HTTPException(422, f"Campo '{campo}' vazio.")
    return t


@app.post("/api/atendimentos/{aid}/enviar")
def enviar(aid: str, dados: dict, db: Session = Depends(sessao)) -> dict:
    a = _obter(db, aid)
    texto = _texto(dados)
    if a.origem == "movidesk":
        em_aberto = db.scalar(select(AcaoMovidesk.id).where(
            AcaoMovidesk.atendimento_id == a.id, AcaoMovidesk.tipo == "responder",
            AcaoMovidesk.estado.in_(("pendente", "erro"))))
        if em_aberto:
            raise HTTPException(409, "Já existe uma resposta em andamento para este ticket. "
                                     "Se ela falhou, use “Tentar de novo” no aviso vermelho.")
        regras.ao_enviar(db, a, texto)
    casos.aprender(db, a, texto, [])
    a.texto_enviado, a.etapa, a.cliente_respondeu, a.erro_acao = texto, "aguardando_cliente", False, ""
    db.commit()
    _mudou(a)
    from . import monitor
    monitor.acordar()
    return {"ok": True, "copiar": a.origem == "bootcomp"}


@app.post("/api/atendimentos/{aid}/salvar")
def salvar(aid: str, dados: dict, db: Session = Depends(sessao)) -> dict:
    a = _obter(db, aid)
    texto = _texto(dados)
    casos.aprender(db, a, texto, [])
    a.texto_enviado, a.etapa, a.concluido_em = texto, "concluido", agora()
    db.commit()
    _mudou(a)
    return {"ok": True}


@app.post("/api/atendimentos/{aid}/concluir")
def concluir(aid: str, db: Session = Depends(sessao)) -> dict:
    a = _obter(db, aid)
    a.etapa, a.concluido_em = "concluido", agora()
    db.commit()
    _mudou(a)
    return {"ok": True}


@app.post("/api/atendimentos/{aid}/ajuste")
def ajuste(aid: str, dados: dict, db: Session = Depends(sessao)) -> dict:
    a = _obter(db, aid)
    if dados.get("texto"):
        a.rascunho = str(dados["texto"])
    trabalho.pedir(db, a, "ajuste", _texto(dados, "pedido"))
    return {"ok": True}


@app.post("/api/atendimentos/{aid}/mensagem")
def mensagem(aid: str, dados: dict, db: Session = Depends(sessao)) -> dict:
    a = _obter(db, aid)
    texto = str(dados.get("texto") or "").strip()
    itens = dados.get("anexos") or []
    if not texto and not itens:
        raise HTTPException(422, "Escreva uma mensagem ou anexe um arquivo.")
    if dados.get("canal") == "artefatos":
        _checar_artefato(a)
    try:
        salvos = anexos.guardar(a.id, itens)
    except anexos.AnexoRecusado as e:
        raise HTTPException(422, str(e)) from None
    if dados.get("canal") == "artefatos":
        return _artefato(db, a, mensagem=texto, anexos_msg=salvos)
    db.add(Mensagem(atendimento_id=a.id, autor="voce", texto=texto, anexos=salvos))
    db.commit()
    pedido = texto or "Analise o(s) anexo(s) que enviei nesta mensagem."
    if salvos and texto:
        pedido += " (veja os anexos desta mensagem)"
    trabalho.pedir(db, a, "conversa", pedido)
    return {"ok": True}


@app.get("/api/atendimentos/{aid}/anexos/{arquivo:path}")
def baixar_anexo(aid: str, arquivo: str) -> FileResponse:
    caminho = anexos.caminho(aid, arquivo)
    if caminho is None:
        raise HTTPException(404, "Anexo não encontrado.")
    return FileResponse(caminho, filename=caminho.name.split("-", 1)[-1])


@app.post("/api/atendimentos/{aid}/artefato")
def artefato(aid: str, dados: dict, db: Session = Depends(sessao)) -> dict:
    """Envia o pedido (conferido ou editado pelo técnico) ao agente de artefatos, ou responde a uma pergunta dele."""
    a = _obter(db, aid)
    pedido = dados.get("pedido")
    if pedido is not None and not isinstance(pedido, dict):
        raise HTTPException(422, "Pedido inválido.")
    return _artefato(db, a, mensagem=str(dados.get("mensagem") or "").strip(), pedido=pedido)


def _checar_artefato(a: Atendimento, pedido: dict | None = None) -> None:
    estado = (a.artefato or {}).get("estado")
    if estado in trabalho.ATIVOS_ARTEFATO:
        raise HTTPException(409, "O agente de artefatos já está trabalhando neste atendimento.")
    if pedido is None and not (a.artefato or {}).get("pedido"):
        raise HTTPException(422, "Não há pedido de artefato para enviar.")


def _artefato(db: Session, a: Atendimento, mensagem: str = "", pedido: dict | None = None,
              anexos_msg: list[dict] | None = None) -> dict:
    _checar_artefato(a, pedido)
    trabalho.pedir_artefato(db, a, mensagem=mensagem, pedido=pedido, anexos_msg=anexos_msg)
    return {"ok": True}


@app.post("/api/atendimentos/{aid}/gerar")
def gerar(aid: str, db: Session = Depends(sessao)) -> dict:
    a = _obter(db, aid)
    caminho = trabalho.despachar(db, a, ajustes.efetiva(db), forcar=True)
    return {"caminho": caminho}


@app.post("/api/atendimentos/{aid}/linha")
def trocar_linha(aid: str, dados: dict, db: Session = Depends(sessao)) -> dict:
    a = _obter(db, aid)
    linha = str(dados.get("linha") or "")
    if linha not in (*LINHAS, "sem_linha"):
        raise HTTPException(422, "Linha inválida.")
    a.linha = linha
    db.commit()
    _mudou(a)
    return {"ok": True}


@app.post("/api/atendimentos/{aid}/aprender")
def aprender(aid: str, dados: dict, db: Session = Depends(sessao)) -> dict:
    a = _obter(db, aid)
    nomes = [n for n in [a.solicitante, *(h.get("autor", "") for h in a.historico or [])] if n]
    c = Caso(linha=a.linha if a.linha in LINHAS else "contabil", origem="manual", confianca=0.6,
             problema=lgpd.anonimizar(casos.texto_do_problema(a), nomes)[:1500],
             solucao=lgpd.anonimizar(_texto(dados), nomes)[:4000], atendimento_ref=f"{a.origem}:{a.chave_externa}")
    db.add(c)
    db.commit()
    return {"id": c.id}


@app.delete("/api/atendimentos/{aid}")
def remover(aid: str, db: Session = Depends(sessao)) -> dict:
    a = _obter(db, aid)
    a.removido = True
    db.commit()
    _mudou(a)
    return {"ok": True}


@app.post("/api/acoes/{acao_id}/tentar")
def tentar_de_novo(acao_id: int, db: Session = Depends(sessao)) -> dict:
    """Nova tentativa manual de uma ação que falhou: retoma do passo que faltou (não repete resposta nem macro)."""
    acao = db.get(AcaoMovidesk, acao_id)
    if acao is None or acao.estado != "erro":
        raise HTTPException(409, "Esta ação não está com falha.")
    acao.estado, acao.erro = "pendente", ""
    db.commit()
    from . import monitor
    monitor.acordar()
    return {"ok": True}


@app.post("/api/teste/atendimento")
def teste_atendimento(dados: dict, db: Session = Depends(sessao)) -> dict:
    if config.carregar().ambiente != "desenvolvimento":
        raise HTTPException(404)
    n = db.query(Atendimento).filter(Atendimento.chave_externa.like("teste-%")).count() + 1
    a = coleta._novo_atendimento(dados.get("origem") or "movidesk", f"teste-{n}", {
        "titulo": str(dados.get("titulo") or "Atendimento de teste")[:200],
        "descricao": str(dados.get("texto") or ""), "solicitante": "Cliente de teste", "fila": "Teste",
        "historico": [{"id": "1", "data": "", "autor": "Cliente de teste", "tipo": "cliente",
                       "texto": str(dados.get("texto") or "")}]})
    db.add(a)
    db.commit()
    trabalho.despachar(db, a, ajustes.efetiva(db))
    _mudou(a)
    return _resumo(a)


# ---------- base de conhecimento ----------

def _caso(c: Caso) -> dict:
    return {"id": c.id, "linha": c.linha, "linha_nome": NOMES.get(c.linha, c.linha), "problema": c.problema,
            "solucao": c.solucao, "origem": c.origem, "confianca": round(c.confianca, 2), "usos": c.usos,
            "aprovacoes": c.aprovacoes, "correcoes": c.correcoes, "ativo": c.ativo,
            "atendimento_ref": c.atendimento_ref, "atualizado_em": c.atualizado_em}


@app.get("/api/casos")
def listar_casos(linha: str = "", revisar: bool = False, db: Session = Depends(sessao)) -> list[dict]:
    q = select(Caso)
    if linha:
        q = q.where(Caso.linha == linha)
    if revisar:
        q = q.where(Caso.confianca < 0.6)
    return [_caso(c) for c in db.scalars(q.order_by(Caso.atualizado_em.desc()))]


@app.post("/api/casos")
def criar_caso(dados: dict, db: Session = Depends(sessao)) -> dict:
    linha = str(dados.get("linha") or "")
    if linha not in LINHAS:
        raise HTTPException(422, "Linha inválida.")
    c = Caso(linha=linha, origem="manual", confianca=0.6, problema=lgpd.anonimizar(_texto(dados, "problema")),
             solucao=lgpd.anonimizar(_texto(dados, "solucao")))
    db.add(c)
    db.commit()
    return _caso(c)


@app.put("/api/casos/{cid}")
def editar_caso(cid: int, dados: dict, db: Session = Depends(sessao)) -> dict:
    c = db.get(Caso, cid)
    if c is None:
        raise HTTPException(404)
    for campo in ("problema", "solucao"):
        if dados.get(campo):
            setattr(c, campo, lgpd.anonimizar(str(dados[campo])))
    if dados.get("linha") in LINHAS:
        c.linha = dados["linha"]
    if "ativo" in dados:
        c.ativo = bool(dados["ativo"])
    db.commit()
    return _caso(c)


@app.delete("/api/casos/{cid}")
def apagar_caso(cid: int, db: Session = Depends(sessao)) -> dict:
    c = db.get(Caso, cid)
    if c:
        db.delete(c)
        db.commit()
    return {"ok": True}


# ---------- agentes e configuração ----------

@app.get("/api/agentes")
def listar_agentes(db: Session = Depends(sessao)) -> list[dict]:
    m = agentes.metricas(db)
    return [{**agentes.perfil(l), "nome_linha": NOMES[l], "metricas": m[l]} for l in agentes.LINHAS]


@app.get("/api/config")
def ler_config(db: Session = Depends(sessao)) -> dict:
    return ajustes.para_tela(db)


@app.put("/api/config")
def gravar_config(dados: dict, db: Session = Depends(sessao)) -> dict:
    ajustes.gravar(db, dados)
    return ajustes.para_tela(db)


# ---------- agente local ----------

@app.get("/api/agente/trabalho", dependencies=[Depends(exigir_chave)])
def agente_trabalho(fila: str = "", db: Session = Depends(sessao)) -> dict:
    return {"pacote": trabalho.pegar(db, fila=fila)}


@app.post("/api/agente/resultado", dependencies=[Depends(exigir_chave)])
def agente_resultado(dados: dict, db: Session = Depends(sessao)) -> dict:
    try:
        trabalho.receber_resultado(db, dados)
    except trabalho.ResultadoInvalido as e:
        raise HTTPException(422, str(e)) from e
    return {"ok": True}


@app.post("/api/agente/andamento", dependencies=[Depends(exigir_chave)])
def agente_andamento(dados: dict, db: Session = Depends(sessao)) -> dict:
    trabalho.andamento(db, str(dados.get("pacote_id") or ""), str(dados.get("passo") or ""))
    return {"ok": True}


# ---------- extensão do Chrome ----------

@app.get("/api/extensao/pedidos", dependencies=[Depends(exigir_chave)])
def extensao_pedidos(db: Session = Depends(sessao)) -> dict:
    cfg = ajustes.efetiva(db)
    acompanhar = [a.chave_externa for a in db.scalars(select(Atendimento).where(
        Atendimento.origem == "bootcomp", Atendimento.etapa != "concluido", Atendimento.removido.is_(False)))]
    return {"pedidos": ponte.movidesk.entregar(), "intervalo_min": cfg.intervalo_min,
            "movidesk_url": cfg.movidesk_url, "acompanhar": acompanhar[:150]}


@app.post("/api/extensao/respostas", dependencies=[Depends(exigir_chave)])
def extensao_respostas(dados: dict) -> dict:
    return {"recebidas": ponte.movidesk.responder(dados.get("respostas") or [])}


@app.post("/api/coleta/bootcomp", dependencies=[Depends(exigir_chave)])
def coleta_bootcomp(dados: dict, db: Session = Depends(sessao)) -> dict:
    r = coleta.processar_bootcomp(db, dados)
    ponte.bootcomp_estado.update({"ultimo_contato": agora().timestamp(), "erro": r.get("erro", ""),
                                  "lidas": len(dados.get("conversas") or [])})
    cfg = ajustes.efetiva(db)
    for aid in r["novos"] + r["cliente_respondeu"]:
        a = db.get(Atendimento, aid)
        if a:
            trabalho.despachar(db, a, cfg)
    if r["novos"] or r["atualizados"] or r.get("encerrados"):
        tempo_real.avisar("atendimentos", {})
    return r


@app.websocket("/ws")
async def ws(websocket: WebSocket):
    await tempo_real.atender(websocket)


# ---------- tela ----------

@app.middleware("http")
async def conferir_versao_da_tela(request, call_next):
    """A tela sempre confere com a Central se há versão nova (responde 304 quando não mudou)."""
    resposta = await call_next(request)
    caminho = request.url.path
    if caminho == "/" or caminho.startswith("/static/"):
        resposta.headers["Cache-Control"] = "no-cache"
    return resposta


if ESTATICOS.exists():
    app.mount("/static", StaticFiles(directory=ESTATICOS), name="static")


@app.get("/")
def tela():
    arq = Path(ESTATICOS) / "index.html"
    if not arq.exists():
        raise HTTPException(404, "Tela ainda não instalada.")
    return FileResponse(arq)
