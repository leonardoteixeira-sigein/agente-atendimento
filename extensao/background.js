"use strict";
// Extensão da Central de Atendimentos: transporte para o Movidesk e ponte do BootComp.
// A cada 30 s pergunta à Central se há pedidos (leitura de filas, macro, status, resposta) e os executa com a
// sessão do usuário no Movidesk: primeiro dentro de uma aba aberta do Movidesk (igual à tela); sem aba, direto.

const PADRAO = { central: "http://127.0.0.1:8000", chave: "" };
let rapidoAte = 0;
let rodando = false;

async function cfg() {
  const c = await chrome.storage.local.get(["central", "chave"]);
  return { central: (c.central || PADRAO.central).replace(/\/$/, ""), chave: c.chave || "" };
}

async function gravarEstado(parcial) {
  const { estado = {} } = await chrome.storage.local.get("estado");
  await chrome.storage.local.set({ estado: { ...estado, ...parcial, em: Date.now() } });
}

async function central(metodo, caminho, corpo) {
  const c = await cfg();
  if (!c.chave) throw new Error("Cole a chave da Central no botão da extensão.");
  const r = await fetch(c.central + caminho, {
    method: metodo,
    headers: { Authorization: "Bearer " + c.chave, "Content-Type": "application/json" },
    body: corpo ? JSON.stringify(corpo) : undefined,
  });
  if (r.status === 401) throw new Error("A Central recusou a chave. Copie de novo em Configurações.");
  if (!r.ok) throw new Error("Central respondeu " + r.status);
  return r.json();
}

// ---------- Movidesk ----------

// roda dentro da aba do Movidesk (mesma origem, mesma sessão da tela)
async function pedirNaPagina(base, metodo, caminho, dados) {
  const opcoes = {
    method: metodo, credentials: "include", redirect: "manual",
    headers: { "X-Requested-With": "XMLHttpRequest", Accept: "application/json, text/javascript, */*; q=0.01" },
  };
  if (dados) {
    opcoes.headers["Content-Type"] = "application/x-www-form-urlencoded; charset=UTF-8";
    opcoes.body = new URLSearchParams(dados).toString();
  }
  try {
    const r = await fetch(base + caminho, opcoes);
    if (r.type === "opaqueredirect") return { status: 302, texto: "" };
    return { status: r.status, texto: await r.text() };
  } catch (e) {
    return { status: 0, texto: String(e && e.message || e) };
  }
}

async function abaMovidesk(base) {
  const host = new URL(base).host;
  const abas = await chrome.tabs.query({ url: `https://${host}/*` });
  return abas.find((a) => a.status === "complete" && !a.discarded) || abas[0];
}

async function executarPedido(base, p) {
  const aba = await abaMovidesk(base);
  if (aba) {
    try {
      const [res] = await chrome.scripting.executeScript({
        target: { tabId: aba.id }, world: "MAIN", func: pedirNaPagina, args: [base, p.metodo, p.caminho, p.dados],
      });
      if (res && res.result) return { ...res.result, via: "aba" };
    } catch (e) { /* aba recarregando */ }
    // POST muda o Movidesk: se a tentativa na aba começou e não voltou, não repete por fora (evita resposta dupla)
    if (p.metodo !== "GET") return { status: 0, texto: "A aba do Movidesk recarregou durante a gravação; resultado incerto. Confira no Movidesk.", via: "aba" };
  }
  return { ...(await pedirNaPagina(base, p.metodo, p.caminho, p.dados)), via: "direto" };
}

async function pulso() {
  if (rodando) return;
  rodando = true;
  try {
    const r = await central("GET", "/api/extensao/pedidos");
    await chrome.storage.local.set({ intervalo_min: r.intervalo_min || 2, acompanhar: r.acompanhar || [] });
    const pedidos = r.pedidos || [];
    if (pedidos.length) rapidoAte = Date.now() + 120000;
    let via = "";
    for (const p of pedidos) {
      const res = await executarPedido(r.movidesk_url, p);
      via = res.via;
      // devolve cada resposta na hora: a Central não fica esperando o lote inteiro
      await central("POST", "/api/extensao/respostas", { respostas: [{ id: p.id, status: res.status, texto: res.texto }] });
    }
    await gravarEstado({ central: "ok", erro: "", ...(via ? { movidesk_via: via, movidesk_em: Date.now() } : {}) });
  } catch (e) {
    await gravarEstado({ central: "erro", erro: String(e && e.message || e) });
  } finally {
    rodando = false;
  }
  if (Date.now() < rapidoAte) setTimeout(pulso, 1000);
}

chrome.alarms.create("pulso", { periodInMinutes: 0.5 });
chrome.alarms.onAlarm.addListener((a) => { if (a.name === "pulso") pulso(); });
chrome.runtime.onStartup.addListener(pulso);
chrome.runtime.onInstalled.addListener(pulso);

// a página da Central pede "acordar" depois de Enviar ao cliente
chrome.runtime.onMessageExternal.addListener((msg, _de, responder) => {
  if (msg && msg.tipo === "acordar") { rapidoAte = Date.now() + 120000; pulso(); responder({ ok: true }); }
});

// ---------- BootComp (content script) e popup ----------
chrome.runtime.onMessage.addListener((msg, _de, responder) => {
  (async () => {
    try {
      if (msg.tipo === "config_bootcomp") {
        const c = await chrome.storage.local.get(["intervalo_min", "acompanhar"]);
        return responder({ intervalo_min: c.intervalo_min || 2, acompanhar: c.acompanhar || [] });
      }
      if (msg.tipo === "bootcomp") {
        const r = await central("POST", "/api/coleta/bootcomp", msg.dados);
        if (Array.isArray(r.acompanhar)) await chrome.storage.local.set({ acompanhar: r.acompanhar });
        await gravarEstado({ bootcomp_em: Date.now(), bootcomp_erro: msg.dados.erro || "" });
        return responder({ ok: true, acompanhar: r.acompanhar || [] });
      }
      if (msg.tipo === "testar") { await pulso(); const { estado } = await chrome.storage.local.get("estado"); return responder(estado || {}); }
      responder({});
    } catch (e) {
      responder({ ok: false, erro: String(e && e.message || e) });
    }
  })();
  return true;
});
