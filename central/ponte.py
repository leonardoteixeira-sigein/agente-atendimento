"""Ponte com a extensão do Chrome: a Central pede uma chamada HTTP ao Movidesk, a extensão faz com a sessão do
usuário e devolve a resposta. A Central espera (bloqueando a thread que pediu) até a resposta ou o tempo acabar."""
from __future__ import annotations

import itertools
import threading
import time


class PonteFalhou(Exception):
    pass


class _Pedido:
    def __init__(self, id_: int, metodo: str, caminho: str, dados):
        self.id, self.metodo, self.caminho, self.dados = id_, metodo, caminho, dados
        self.evento = threading.Event()
        self.resposta: dict | None = None
        self.entregue_em = 0.0


class Ponte:
    REENTREGA = 30.0
    CONECTADA = 90.0

    def __init__(self):
        self._trava = threading.Lock()
        self._ids = itertools.count(1)
        self._pedidos: dict[int, _Pedido] = {}
        self.ultimo_contato = 0.0
        self.sessao_expirada = False
        self.erro = ""

    def conectada(self) -> bool:
        return time.time() - self.ultimo_contato < self.CONECTADA

    def estado(self) -> dict:
        return {"conectada": self.conectada(), "ultimo_contato": self.ultimo_contato,
                "sessao_expirada": self.sessao_expirada, "erro": self.erro,
                "pendentes": len(self._pedidos)}

    def requisitar(self, metodo: str, caminho: str, dados: list[tuple[str, str]] | None = None,
                   timeout: float = 60) -> dict:
        with self._trava:
            p = _Pedido(next(self._ids), metodo, caminho, dados)
            self._pedidos[p.id] = p
        try:
            if not p.evento.wait(timeout):
                raise PonteFalhou("A extensão do Chrome não respondeu a tempo. O Chrome está aberto com a extensão?")
            return p.resposta or {"status": 0, "texto": ""}
        finally:
            with self._trava:
                self._pedidos.pop(p.id, None)

    def entregar(self) -> list[dict]:
        agora = time.time()
        self.ultimo_contato = agora
        saida = []
        with self._trava:
            for p in self._pedidos.values():
                # POST muda o Movidesk: entregue uma única vez (reentregar poderia duplicar resposta ou macro)
                reentregar = p.metodo == "GET" and agora - p.entregue_em > self.REENTREGA
                if p.resposta is None and (not p.entregue_em or reentregar):
                    p.entregue_em = agora
                    saida.append({"id": p.id, "metodo": p.metodo, "caminho": p.caminho,
                                  "dados": [list(x) for x in (p.dados or [])] if p.dados is not None else None})
        return saida

    def responder(self, respostas: list[dict]) -> int:
        self.ultimo_contato = time.time()
        n = 0
        with self._trava:
            for r in respostas:
                p = self._pedidos.get(int(r.get("id") or 0))
                if p and p.resposta is None:
                    p.resposta = {"status": int(r.get("status") or 0), "texto": str(r.get("texto") or "")}
                    p.evento.set()
                    n += 1
        return n


movidesk = Ponte()
bootcomp_estado: dict = {"ultimo_contato": 0.0, "erro": "", "lidas": 0}
