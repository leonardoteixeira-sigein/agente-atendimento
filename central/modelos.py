"""Tabelas da Central."""
from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import JSON, Boolean, DateTime, Float, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from .banco import Base


def agora() -> datetime:
    return datetime.now(timezone.utc)


def _uuid() -> str:
    return uuid.uuid4().hex[:12]


class Atendimento(Base):
    __tablename__ = "atendimentos"
    __table_args__ = (UniqueConstraint("origem", "chave_externa"),)

    id: Mapped[str] = mapped_column(String(12), primary_key=True, default=_uuid)
    origem: Mapped[str] = mapped_column(String(10))  # movidesk | bootcomp
    chave_externa: Mapped[str] = mapped_column(String(64))  # nº do ticket ou id do chat
    movidesk_id: Mapped[str] = mapped_column(String(40), default="")
    titulo: Mapped[str] = mapped_column(String(200), default="")
    descricao: Mapped[str] = mapped_column(Text, default="")
    solicitante: Mapped[str] = mapped_column(String(200), default="")
    entidade: Mapped[str] = mapped_column(String(200), default="")
    categoria: Mapped[str] = mapped_column(String(100), default="")
    fila: Mapped[str] = mapped_column(String(100), default="")
    filas: Mapped[list] = mapped_column(JSON, default=list)
    urgencia: Mapped[str] = mapped_column(String(60), default="")
    prazo: Mapped[str] = mapped_column(String(40), default="")
    status_externo: Mapped[str] = mapped_column(String(60), default="")
    responsavel_externo: Mapped[str] = mapped_column(String(100), default="")
    ultima_acao_data: Mapped[str] = mapped_column(String(40), default="")
    linha: Mapped[str] = mapped_column(String(20), default="sem_linha")
    dificuldade: Mapped[int] = mapped_column(Integer, default=1)
    etapa: Mapped[str] = mapped_column(String(20), default="novo")
    historico: Mapped[list] = mapped_column(JSON, default=list)
    diagnostico: Mapped[str] = mapped_column(Text, default="")
    rascunho: Mapped[str] = mapped_column(Text, default="")
    confianca: Mapped[str] = mapped_column(String(10), default="")
    fontes: Mapped[list] = mapped_column(JSON, default=list)
    perguntas: Mapped[list] = mapped_column(JSON, default=list)
    caso_usado_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    sessao_claude: Mapped[str] = mapped_column(String(80), default="")
    cliente_respondeu: Mapped[bool] = mapped_column(Boolean, default=False)
    saiu_da_fila: Mapped[bool] = mapped_column(Boolean, default=False)
    ausencias: Mapped[int] = mapped_column(Integer, default=0)
    removido: Mapped[bool] = mapped_column(Boolean, default=False)
    macro_aplicada: Mapped[bool] = mapped_column(Boolean, default=False)
    assumido: Mapped[bool] = mapped_column(Boolean, default=False)  # a Central já mexeu no status/macro deste ticket
    etapa_anterior: Mapped[str] = mapped_column(String(20), default="")  # para restaurar quando volta à fila
    erro_acao: Mapped[str] = mapped_column(Text, default="")
    texto_enviado: Mapped[str] = mapped_column(Text, default="")
    progresso: Mapped[list] = mapped_column(JSON, default=list)
    # agente de artefatos: {pedido, estado (sugerido|na_fila|trabalhando|pergunta|concluido|erro), sessao, branch,
    # pr_url, artefatos, conferencia, mensagem}
    artefato: Mapped[dict] = mapped_column(JSON, default=dict)
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=agora)
    atualizado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=agora, onupdate=agora)
    rascunho_em: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    concluido_em: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class Mensagem(Base):
    __tablename__ = "mensagens"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    atendimento_id: Mapped[str] = mapped_column(String(12), index=True)
    autor: Mapped[str] = mapped_column(String(10))  # voce | agente | artefatos
    canal: Mapped[str] = mapped_column(String(10), default="linha")  # linha | artefatos
    texto: Mapped[str] = mapped_column(Text)
    anexos: Mapped[list] = mapped_column(JSON, default=list)  # [{nome, arquivo, tipo, tamanho}]
    alterou_resposta: Mapped[bool] = mapped_column(Boolean, default=False)  # o agente mudou a resposta ao cliente
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=agora)


class Caso(Base):
    __tablename__ = "casos"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    linha: Mapped[str] = mapped_column(String(20))
    problema: Mapped[str] = mapped_column(Text)
    solucao: Mapped[str] = mapped_column(Text)
    origem: Mapped[str] = mapped_column(String(12), default="manual")  # enviado | correcao | manual | licao
    confianca: Mapped[float] = mapped_column(Float, default=0.5)
    usos: Mapped[int] = mapped_column(Integer, default=0)
    aprovacoes: Mapped[int] = mapped_column(Integer, default=0)
    correcoes: Mapped[int] = mapped_column(Integer, default=0)
    ativo: Mapped[bool] = mapped_column(Boolean, default=True)
    atendimento_ref: Mapped[str] = mapped_column(String(80), default="")
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=agora)
    atualizado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=agora, onupdate=agora)


class Pacote(Base):
    __tablename__ = "pacotes"
    id: Mapped[str] = mapped_column(String(12), primary_key=True, default=_uuid)
    atendimento_id: Mapped[str] = mapped_column(String(12), index=True)
    tipo: Mapped[str] = mapped_column(String(10))  # novo | ajuste | conversa | licao | artefato
    estado: Mapped[str] = mapped_column(String(10), default="pendente")  # pendente | pego | feito | erro
    conteudo: Mapped[dict] = mapped_column(JSON, default=dict)
    resultado: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=agora)
    pego_em: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    feito_em: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class AcaoMovidesk(Base):
    __tablename__ = "acoes_movidesk"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    atendimento_id: Mapped[str] = mapped_column(String(12), index=True)
    tipo: Mapped[str] = mapped_column(String(20))  # macro_iniciar | macro_encaminhar | status | responder
    parametros: Mapped[dict] = mapped_column(JSON, default=dict)
    estado: Mapped[str] = mapped_column(String(10), default="pendente")  # pendente | feito | erro
    erro: Mapped[str] = mapped_column(Text, default="")
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=agora)
    feito_em: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class Ajuste(Base):
    __tablename__ = "ajustes"
    chave: Mapped[str] = mapped_column(String(60), primary_key=True)
    valor: Mapped[dict | list | str | int | float | bool | None] = mapped_column(JSON, nullable=True)
