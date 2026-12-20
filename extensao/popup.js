"use strict";
const $ = (id) => document.getElementById(id);
const hora = (t) => (t ? new Date(t).toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" }) : "");

function ponto(id, cor, texto) { $("d-" + id).style.background = cor; $("t-" + id).textContent = texto; }

function mostrar(e = {}) {
  ponto("central", e.central === "ok" ? "#16a34a" : e.central ? "#dc2626" : "#94a3b8",
    e.central === "ok" ? "Central conectada" : e.central ? "Central com problema" : "Central: ainda não testada");
  ponto("md", e.movidesk_em ? "#16a34a" : "#94a3b8",
    e.movidesk_em ? `Movidesk: último pedido às ${hora(e.movidesk_em)} (${e.movidesk_via === "aba" ? "pela aba" : "direto"})` : "Movidesk: nenhum pedido ainda");
  ponto("bc", e.bootcomp_erro ? "#d97706" : e.bootcomp_em ? "#16a34a" : "#94a3b8",
    e.bootcomp_erro ? "BootComp: " + e.bootcomp_erro : e.bootcomp_em ? `BootComp: lido às ${hora(e.bootcomp_em)}` : "BootComp: abra a aba do BootComp");
  $("erro").textContent = e.erro || "";
}

(async () => {
  const c = await chrome.storage.local.get(["chave", "central", "estado"]);
  $("chave").value = c.chave || "";
  $("central").value = c.central || "http://127.0.0.1:8000";
  mostrar(c.estado);
})();

$("salvar").onclick = async () => {
  await chrome.storage.local.set({ chave: $("chave").value.trim(), central: $("central").value.trim() || "http://127.0.0.1:8000" });
  $("erro").textContent = "Testando…";
  chrome.runtime.sendMessage({ tipo: "testar" }, (e) => mostrar(e || {}));
};
