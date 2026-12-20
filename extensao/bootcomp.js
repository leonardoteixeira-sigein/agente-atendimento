"use strict";
// Leitura dos seus chats no BootComp (só leitura: nada é enviado ao cliente).
// Lógica portada do script v1.4 do projeto antigo; o envio à Central passa pelo background da extensão.
(function () {
  const LIDER = "central-bootcomp-lider", EU = Math.random().toString(36).slice(2);
  const FECHADO = /clos|finish|resolv|encerr|finaliz|fechad|arquiv|done|ended|conclu/i;
  const espera = (ms) => new Promise((r) => setTimeout(r, ms));
  const pega = (o, ...ks) => { for (const k of ks) { const v = o && o[k]; if (v !== undefined && v !== null && v !== "") return v; } return undefined; };
  const cache = {};
  let CFG = null;

  const fundo = (msg) => new Promise((ok) => {
    try { chrome.runtime.sendMessage(msg, (r) => { void chrome.runtime.lastError; ok(r || {}); }); } catch (e) { ok({}); }
  });
  const enviar = (dados) => fundo({ tipo: "bootcomp", dados });

  function souLider() {
    try {
      const v = JSON.parse(localStorage.getItem(LIDER) || "null");
      if (!v || v.id === EU || Date.now() - v.t > 150000) { localStorage.setItem(LIDER, JSON.stringify({ id: EU, t: Date.now() })); return true; }
      return false;
    } catch (e) { return true; }
  }

  // sessão do Supabase que o próprio BootComp guarda no navegador
  function sessao() {
    for (const k of Object.keys(localStorage)) {
      if (!/^sb-.*-auth-token$/.test(k)) continue;
      let v = localStorage.getItem(k) || "";
      if (v.startsWith("base64-")) { try { v = atob(v.slice(7)); } catch (e) { /* segue */ } }
      try { const j = JSON.parse(v); const s = j.currentSession || j; if (s && s.access_token) return { token: s.access_token, user: (s.user || {}).id, ref: k.slice(3, -11) }; } catch (e) { /* segue */ }
    }
    return null;
  }

  async function texto(u) {
    try { const r = await fetch(u, { credentials: "same-origin" }); if (r.ok) return await r.text(); } catch (e) { /* segue */ }
    return "";
  }

  async function config(ref) {
    if (CFG && CFG.key) return CFG;
    const fontes = [...new Set([...document.scripts].map((s) => s.src)
      .concat(performance.getEntriesByType("resource").map((e) => e.name))
      .filter((u) => /\.js(\?|$)/.test(u) && u.startsWith(location.origin)))];
    let url = ref ? `https://${ref}.supabase.co` : null, key = null;
    for (const u of fontes) {
      const t = await texto(u);
      if (!t || t.trim().startsWith("<")) continue;
      if (!url) url = (t.match(/https:\/\/[a-z0-9]+\.supabase\.co/) || [])[0] || null;
      const pubs = (t.match(/sb_publishable_[A-Za-z0-9_\-]{20,}/g) || []).sort((a, b) => b.length - a.length);
      if (pubs[0]) { key = pubs[0]; break; }
      const jwts = t.match(/eyJ[A-Za-z0-9_\-]+\.eyJ[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+/g) || [];
      const anon = jwts.find((j) => { try { const p = j.split(".")[1].replace(/-/g, "+").replace(/_/g, "/"); return /"role":"anon"/.test(atob(p + "=".repeat((4 - p.length % 4) % 4))); } catch (e) { return false; } });
      if (anon) { key = anon; break; }
    }
    CFG = url ? { url, key, fontes: fontes.length } : null;
    return CFG;
  }

  async function rest(cfg, s, caminho) {
    const h = { Authorization: "Bearer " + s.token, Accept: "application/json" };
    if (cfg.key) h.apikey = cfg.key;
    const r = await fetch(cfg.url + "/rest/v1/" + caminho, { headers: h });
    const t = await r.text();
    if (!r.ok) throw new Error(`HTTP ${r.status} em ${caminho.split("?")[0]}: ${t.slice(0, 160)}`);
    return JSON.parse(t || "[]");
  }

  async function ciclo(acompanhar) {
    const s = sessao();
    if (!s) return enviar({ erro: "Não achei a sessão do BootComp neste navegador (faça login nele)." });
    const cfg = await config(s.ref);
    if (!cfg) return enviar({ erro: "Não achei o endereço do banco do BootComp." });
    if (!cfg.key) return enviar({ erro: `Não achei a chave pública do BootComp (${cfg.fontes} arquivo(s) lidos). Recarregue a aba do BootComp.` });
    let convs;
    try { convs = await rest(cfg, s, `conversations?select=*&assigned_agent_id=eq.${s.user}&status=neq.closed&order=updated_at.desc&limit=200`); }
    catch (e) { convs = await rest(cfg, s, "conversations?select=*&order=updated_at.desc&limit=400"); }
    const chaves = convs[0] ? Object.keys(convs[0]) : [];
    const campoDono = chaves.filter((k) => /assign|agent|attendant|user_id|owner|responsible|operator/i.test(k));
    const minha = (c) => campoDono.some((k) => String(c[k]) === String(s.user));
    const aberta = (c) => { const st = String(pega(c, "status", "state", "situation") || ""); return !FECHADO.test(st) && !c.is_closed && !c.closed_at && !c.finished_at && !c.archived; };
    const minhas = convs.filter((c) => minha(c) && aberta(c));
    const diag = { campos_dono: campoDono, total: convs.length };
    const ids = [...new Set(minhas.map((c) => c.contact_id).filter(Boolean))];
    const contatos = {};
    if (ids.length) { try { (await rest(cfg, s, `contacts?select=*&id=in.(${ids.join(",")})`)).forEach((x) => (contatos[x.id] = x)); } catch (e) { diag.erro_contatos = String(e.message || e); } }
    const setores = {};
    try { (await rest(cfg, s, "departments?select=id,name")).forEach((x) => (setores[x.id] = x.name)); } catch (e) { /* segue */ }
    const conversas = [];
    for (const c of minhas) {
      const marca = String(pega(c, "updated_at", "last_message_at", "last_message_time") || "");
      if (cache[c.id] && cache[c.id].marca === marca && Date.now() - cache[c.id].t < 600000) continue;
      let msgs;
      try { msgs = await rest(cfg, s, `messages?select=*&conversation_id=eq.${c.id}&order=created_at.asc&limit=300`); }
      catch (e) { try { msgs = await rest(cfg, s, `messages?select=*&conversation_id=eq.${c.id}&limit=300`); } catch (e2) { diag.erro_mensagens = String(e2.message || e2); continue; } }
      const ct = contatos[c.contact_id] || {};
      conversas.push({
        id: c.id,
        contato: pega(ct, "name", "push_name", "full_name", "display_name") || pega(c, "contact_name", "name", "title") || pega(ct, "phone", "number") || "Contato",
        telefone: pega(ct, "phone", "number", "phone_number"), empresa: pega(ct, "company", "company_name", "organization"),
        setor: setores[c.department_id] || pega(c, "department_name"), status: pega(c, "status", "state"),
        mensagens: msgs.map((m) => ({
          id: m.id, data: pega(m, "created_at", "timestamp", "sent_at"),
          de_mim: !!(pega(m, "from_me", "fromMe", "is_from_me") || /out|agent|user|bot|operator|attendant/i.test(String(pega(m, "direction", "sender_type", "origin") || ""))),
          autor: pega(m, "sender_name", "author_name", "author"),
          texto: String(pega(m, "content", "body", "text", "message", "caption") || "").slice(0, 6000),
          tipo: pega(m, "message_type", "type", "media_type"), anexo: pega(m, "media_name", "file_name", "media_url"),
        })),
      });
      cache[c.id] = { marca, t: Date.now() };
    }
    const abertasIds = new Set(minhas.map((c) => String(c.id)));
    const conferir = (acompanhar || []).filter((id) => !abertasIds.has(String(id))).slice(0, 100);
    let situacao = [];
    if (conferir.length) {
      try { situacao = await rest(cfg, s, `conversations?select=id,status,assigned_agent_id,closed_at&id=in.(${conferir.join(",")})`); }
      catch (e) { diag.erro_situacao = String(e.message || e); }
    }
    return enviar({ lidas: convs.length, minhas: minhas.length, abertas: minhas.map((c) => c.id), conversas, situacao, eu: s.user, diagnostico: diag });
  }

  (async function laco() {
    await espera(5000);
    for (;;) {
      const c = await fundo({ tipo: "config_bootcomp" });
      if (souLider()) {
        try { await ciclo(c.acompanhar); }
        catch (e) { await enviar({ erro: String((e && e.message) || e).slice(0, 300) }); }
      }
      await espera(Math.max(1, Number(c.intervalo_min) || 2) * 60000);
    }
  })();
})();
