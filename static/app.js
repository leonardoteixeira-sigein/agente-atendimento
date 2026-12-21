"use strict";
// Central de Atendimentos: tela única. Fala com o servidor pelas rotas /api e recebe avisos pelo /ws.

const LINHAS = {
  contabil: { nome: "Contábil", cor: "var(--cont)", sigla: "C" },
  tesouraria: { nome: "Tesouraria", cor: "var(--tes)", sigla: "T" },
  planejamento: { nome: "Planejamento", cor: "var(--plan)", sigla: "P" },
  prestacao: { nome: "Prestação de contas", cor: "var(--prest)", sigla: "PC" },
  sem_linha: { nome: "Sem linha", cor: "#94a3b8", sigla: "?" },
};
const COLUNAS = [
  ["novo", "Novos"], ["trabalhando", "Agente trabalhando"], ["revisao", "Sua revisão"],
  ["aguardando_cliente", "Aguardando cliente"], ["concluido", "Concluídos hoje"],
];
const ORIGEM_CASO = { enviado: "Enviado ao cliente", correcao: "Sua correção", manual: "Escrito por você", licao: "Lição do agente" };

const estado = { tela: "painel", atendimentos: [], origem: "", linha: "", busca: "", aberto: null,
  baseLinha: "", baseRevisar: false, casoEditando: null, config: null };

// ---------- utilidades ----------
const $ = (s, el = document) => el.querySelector(s);
const esc = (v) => String(v ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const linha = (l) => LINHAS[l] || LINHAS.sem_linha;
const hoje = (d) => d && new Date(d).toDateString() === new Date().toDateString();

async function api(caminho, metodo = "GET", corpo) {
  const r = await fetch(caminho, { method: metodo, headers: corpo ? { "Content-Type": "application/json" } : {},
    body: corpo ? JSON.stringify(corpo) : undefined });
  const dados = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(dados.detail || `Erro ${r.status}`);
  return dados;
}

function toast(texto, erro = false) {
  const t = document.createElement("div");
  t.className = "toast" + (erro ? " erro" : "");
  t.textContent = texto;
  document.body.appendChild(t);
  setTimeout(() => t.remove(), erro ? 7000 : 3500);
}

async function acao(fn, ok) {
  try { await fn(); if (ok) toast(ok); } catch (e) { toast(e.message, true); }
}

function prazoInfo(prazo) {
  if (!prazo) return { txt: "", cls: "g", risco: false };
  const t = Date.parse(prazo);
  if (isNaN(t)) return { txt: prazo, cls: "g", risco: false };
  const h = (t - Date.now()) / 3600000;
  const quando = new Date(t).toLocaleString("pt-BR", { day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" });
  if (h < 0) return { txt: `Prazo vencido (${quando})`, cls: "r", risco: true };
  if (h < 2) return { txt: `Prazo em ${Math.max(1, Math.round(h * 60))} min`, cls: "r", risco: true };
  if (h < 8) return { txt: `Prazo ${quando}`, cls: "w", risco: false };
  return { txt: `Prazo ${quando}`, cls: "g", risco: false };
}

// ---------- navegação ----------
const TITULOS = { painel: "Painel", atendimento: "Atendimento", agentes: "Agentes", base: "Base de conhecimento", config: "Configurações" };

function ir(tela, id) {
  estado.tela = tela;
  document.querySelectorAll(".page").forEach((p) => p.classList.toggle("on", p.id === "tela-" + tela));
  document.querySelectorAll(".navitem").forEach((n) => n.classList.toggle("on", n.dataset.tela === tela || (tela === "atendimento" && n.dataset.tela === "painel")));
  $("#titulo").textContent = TITULOS[tela];
  $("#busca").style.visibility = tela === "painel" ? "visible" : "hidden";
  if (tela === "atendimento") { estado.aberto = id; history.replaceState(null, "", "#a/" + id); return carregarAtendimento(); }
  history.replaceState(null, "", "#" + tela);
  estado.aberto = null;
  if (tela === "painel") return carregarPainel();
  if (tela === "agentes") return carregarAgentes();
  if (tela === "base") return carregarBase();
  if (tela === "config") return carregarConfig();
}

document.querySelectorAll(".navitem").forEach((n) => n.addEventListener("click", () => { fecharGaveta(); ir(n.dataset.tela); }));

// ---------- menu lateral: recolher (computador) e gaveta (celular) ----------
const appEl = document.querySelector(".app");
const ehCelular = () => window.matchMedia("(max-width:760px)").matches;
function aplicarRecolhido(sim) {
  appEl.classList.toggle("recolhido", sim);
  const b = $("#recolher"); b.title = sim ? "Abrir o menu" : "Recolher o menu";
  b.querySelector(".ic").textContent = sim ? "»" : "«";
}
function fecharGaveta() { appEl.classList.remove("gaveta"); }
aplicarRecolhido(localStorage.getItem("menuRecolhido") === "1" || (!localStorage.getItem("menuRecolhido") && window.matchMedia("(max-width:1100px)").matches));
$("#recolher").onclick = () => { const sim = !appEl.classList.contains("recolhido"); localStorage.setItem("menuRecolhido", sim ? "1" : "0"); aplicarRecolhido(sim); };
$("#abrir-menu").onclick = () => appEl.classList.toggle("gaveta");
$("#fundo-gaveta").onclick = fecharGaveta;
document.addEventListener("keydown", (e) => { if (e.key === "Escape") fecharGaveta(); });

// ---------- painel ----------
$("#filtros").addEventListener("click", (e) => {
  const c = e.target.closest(".chip"); if (!c) return;
  if ("origem" in c.dataset) { estado.origem = c.dataset.origem; document.querySelectorAll("[data-origem]").forEach((x) => x.classList.toggle("on", x === c)); }
  if ("linha" in c.dataset) { estado.linha = c.dataset.linha; document.querySelectorAll("[data-linha]").forEach((x) => x.classList.toggle("on", x === c)); }
  desenharPainel();
});
$("#busca").addEventListener("input", (e) => { estado.busca = e.target.value.toLowerCase(); desenharPainel(); });

async function carregarPainel() {
  try { estado.atendimentos = await api("/api/atendimentos"); } catch (e) { toast(e.message, true); }
  desenharPainel();
}

function filtrados() {
  return estado.atendimentos.filter((a) =>
    (!estado.origem || a.origem === estado.origem) && (!estado.linha || a.linha === estado.linha) &&
    (!estado.busca || `${a.numero} ${a.titulo} ${a.solicitante} ${a.entidade}`.toLowerCase().includes(estado.busca)));
}

function desenharPainel() {
  const todos = estado.atendimentos, lista = filtrados();
  $("#n-abertos").textContent = todos.filter((a) => a.etapa !== "concluido").length;
  const comRascunhoHoje = todos.filter((a) => hoje(a.rascunho_em));
  const pelaBase = comRascunhoHoje.filter((a) => a.base).length;
  const kpis = [
    [todos.filter((a) => a.etapa === "novo").length, "Novos"],
    [todos.filter((a) => a.etapa === "revisao").length, "Aguardando sua revisão"],
    [todos.filter((a) => ["novo", "trabalhando", "revisao"].includes(a.etapa) && prazoInfo(a.prazo).risco).length, "Prazo em risco (< 2 h)"],
    [todos.filter((a) => a.etapa === "aguardando_cliente" || (a.etapa === "concluido" && hoje(a.concluido_em))).length, "Respondidos / concluídos hoje"],
    [comRascunhoHoje.length ? Math.round((100 * pelaBase) / comRascunhoHoje.length) + "%" : "—", "Resolvidos pela base hoje (sem IA)"],
  ];
  $("#kpis").innerHTML = kpis.map(([v, l]) => `<div class="kpi"><div class="v">${esc(v)}</div><div class="l">${esc(l)}</div></div>`).join("");
  $("#quadro").innerHTML = COLUNAS.map(([etapa, nome]) => {
    const itens = lista.filter((a) => a.etapa === etapa);
    return `<div class="col"><h3>${esc(nome)} <span>${itens.length}</span></h3>${itens.map(cartao).join("") || '<div class="vazio">Nada aqui</div>'}</div>`;
  }).join("");
}

function cartao(a) {
  const l = linha(a.linha), p = prazoInfo(a.prazo);
  const marcas = [
    a.cliente_respondeu ? '<span class="marca">Cliente respondeu</span>' : "",
    a.saiu_da_fila ? '<span class="marca">Saiu da fila</span>' : "",
    a.erro_acao ? '<span class="marca r">Falha no Movidesk</span>' : "",
  ].join(" ");
  const conf = a.confianca ? `<span class="conf" style="color:${a.confianca === "alta" ? "var(--ok)" : a.confianca === "media" ? "var(--warn)" : "var(--muted)"}">${a.base ? "Base · " : ""}${esc(a.confianca)}</span>` : "";
  return `<div class="card" style="border-left-color:${l.cor}" data-id="${esc(a.id)}">
    <div class="row"><span class="src ${a.origem === "movidesk" ? "md" : "bc"}">${a.origem === "movidesk" ? "MD #" + esc(a.numero) : "BootComp"}</span><span class="tag">${esc(l.nome)}</span></div>
    <div class="t">${esc(a.titulo)}</div>
    <div class="s">${esc(a.entidade || a.solicitante || "")}</div>
    ${marcas.trim() ? `<div style="margin-top:6px">${marcas}</div>` : ""}
    <div class="row" style="margin-top:6px"><span class="sla ${p.cls}">${esc(p.txt)}</span>${conf}</div>
    ${a.etapa === "trabalhando" && a.passo ? `<div class="passo">${esc(a.passo)}</div>` : ""}
  </div>`;
}

$("#quadro").addEventListener("click", (e) => { const c = e.target.closest(".card"); if (c) ir("atendimento", c.dataset.id); });

// ---------- anexos da conversa ----------
const ACEITOS = [".png", ".jpg", ".jpeg", ".gif", ".webp", ".pdf", ".txt", ".csv", ".xml", ".json", ".log", ".md"];
const LIMITE_ANEXO_MB = 10, MAXIMO_ANEXOS = 5;
estado.anexosPendentes = {};

function lerBase64(arquivo) {
  return new Promise((ok, falha) => {
    const r = new FileReader();
    r.onload = () => ok(String(r.result).split(",", 2)[1] || "");
    r.onerror = () => falha(r.error);
    r.readAsDataURL(arquivo);
  });
}

async function adicionarAnexos(aid, arquivos) {
  const lista = (estado.anexosPendentes[aid] = estado.anexosPendentes[aid] || []);
  for (const f of arquivos) {
    let nome = f.name || "print.png";
    if (/^image\.(png|jpe?g)$/i.test(nome) || !f.name) {  // print colado do Windows chega como "image.png"
      const h = new Date(); nome = `print-${String(h.getHours()).padStart(2, "0")}${String(h.getMinutes()).padStart(2, "0")}${String(h.getSeconds()).padStart(2, "0")}.png`;
    }
    const ext = (nome.match(/\.[^.]+$/) || [""])[0].toLowerCase();
    if (!ACEITOS.includes(ext)) return `O tipo de “${nome}” não é aceito. Use imagem, PDF ou texto.`;
    if (f.size > LIMITE_ANEXO_MB * 1024 * 1024) return `“${nome}” passa de ${LIMITE_ANEXO_MB} MB.`;
    if (lista.length >= MAXIMO_ANEXOS) return `No máximo ${MAXIMO_ANEXOS} anexos por mensagem.`;
    const imagem = f.type.startsWith("image/");
    lista.push({ nome, tamanho: f.size, imagem, dados: await lerBase64(f), url: imagem ? URL.createObjectURL(f) : "" });
  }
  return "";
}

function tamanhoTxt(b) { return b > 1048576 ? (b / 1048576).toFixed(1) + " MB" : Math.max(1, Math.round(b / 1024)) + " KB"; }
function iconeAnexo(nome) { return /\.pdf$/i.test(nome) ? "📄" : /\.(png|jpe?g|gif|webp)$/i.test(nome) ? "🖼" : "📝"; }

function pendentesHtml(aid) {
  const lista = estado.anexosPendentes[aid] || [];
  if (!lista.length) return "";
  return `<div class="anexos-pend">${lista.map((x, i) => `<div class="anexo-pend" title="${esc(x.nome)}">${x.imagem ? `<img src="${x.url}" alt="">` : `<span class="ic">${iconeAnexo(x.nome)}</span>`}<span class="nm">${esc(x.nome)}<small>${tamanhoTxt(x.tamanho)}</small></span><button data-tirar="${i}" title="Tirar">✕</button></div>`).join("")}</div>`;
}

function anexosDaMsg(aid, anexos) {
  if (!anexos || !anexos.length) return "";
  return `<div class="anexos-msg">${anexos.map((x) => {
    const url = `/api/atendimentos/${encodeURIComponent(aid)}/anexos/${encodeURIComponent(x.arquivo)}`;
    return x.tipo === "imagem"
      ? `<a class="anexo-img" href="${url}" target="_blank" rel="noopener" title="${esc(x.nome)}"><img src="${url}" alt="${esc(x.nome)}"></a>`
      : `<a class="anexo-arq" href="${url}" target="_blank" rel="noopener">${iconeAnexo(x.nome)} ${esc(x.nome)}</a>`;
  }).join("")}</div>`;
}

// ---------- atendimento ----------
async function carregarAtendimento() {
  const el = $("#tela-atendimento");
  let a;
  try { a = await api("/api/atendimentos/" + estado.aberto); } catch (e) { el.innerHTML = `<div class="alerta">${esc(e.message)}</div>`; return; }
  // A caixa só guarda o texto local se você o editou; se não, mostra a versão nova que o agente gravou.
  const caixa = $("#rascunho") && $("#rascunho").dataset.id === a.id ? $("#rascunho") : null;
  const editado = caixa && caixa.value !== caixa.dataset.base;
  if (!editado) estado.versaoAgente = null;
  else if (editado && (a.rascunho || "") !== caixa.dataset.base) estado.versaoAgente = a.rascunho || "";
  const rascunhoAtual = editado ? caixa.value : null;
  const l = linha(a.linha);
  const ehMd = a.origem === "movidesk";
  const fonteTxt = (f) => f.tipo === "caso" ? `Caso resolvido #${esc(f.ref)}` : f.tipo === "licao" ? `Lição: ${esc(f.ref)}` : `Central de ajuda Betha: ${esc(f.ref)}`;
  const fonteIc = (f) => f.tipo === "caso" ? "✓" : f.tipo === "licao" ? "★" : "?";
  const msgCls = (h) => h.tipo === "cliente" ? "cli" : h.tipo === "interna" ? "int" : "voc";
  const art = a.artefato || {};
  const ativoArt = ["na_fila", "trabalhando"].includes(art.estado);
  if (!estado.canal || estado.canalDe !== a.id) {
    estado.canalDe = a.id;
    estado.novoPedido = false;
    estado.canal = ["pergunta", "na_fila", "trabalhando"].includes(art.estado) ? "artefatos" : "linha";
  }
  const canal = estado.canal;
  const nomeLinha = a.linha === "sem_linha" ? "Agente da linha" : "Agente " + l.nome;
  const msgs = (a.mensagens || []).filter((m) => (m.canal || "linha") === canal);
  const quem = (m) => m.autor === "voce" ? "Você" : m.autor === "artefatos" ? "Agente de artefatos" : nomeLinha;
  const comandoAtual = $("#pergunta") && estado.canalDe === a.id ? $("#pergunta").value : "";
  if (estado.conversaDe !== a.id) { estado.conversaDe = a.id; estado.conversaAberta = art.estado === "pergunta"; }
  const pendente = art.estado === "pergunta";
  const etapaTxt = (COLUNAS.find((c) => c[0] === a.etapa) || [, a.etapa])[1];
  const pz = prazoInfo(a.prazo);
  el.innerHTML = `
    <div class="att-topo">
      <div class="att-linha1">
        <a id="voltar" class="voltar" title="Voltar ao painel">‹ Painel</a>
        <span class="src ${ehMd ? "md" : "bc"}">${ehMd ? "MD #" + esc(a.numero) : "BootComp"}</span>
        <h2 class="att-titulo" title="${esc(a.titulo)}">${esc(a.titulo)}</h2>
        <span class="pilula">${esc(etapaTxt)}</span>
        ${a.confianca ? `<span class="pilula conf-${esc(a.confianca)}">Confiança ${esc(a.confianca)}</span>` : ""}
        ${pz.txt ? `<span class="pilula sla ${pz.cls}">${esc(pz.txt)}</span>` : ""}
        <button class="btn conversa-btn ${estado.conversaAberta ? "on" : ""}" id="abrir-conversa">💬 Conversa com os agentes${pendente ? ' <span class="ponto"></span>' : ""}</button>
      </div>
      <div class="att-linha2">
        <div class="att-acoes">
          ${ehMd ? '<button class="btn p" data-a="enviar">Enviar ao cliente</button>' : '<button class="btn p" data-a="copiar">Copiar e marcar como respondido</button>'}
          <button class="btn" data-a="salvar">Salvar sem enviar</button>
          <button class="btn" data-a="ajuste">Pedir ajuste</button>
          ${["novo", "revisao"].includes(a.etapa) ? '<button class="btn" data-a="gerar">Gerar rascunho</button>' : ""}
          <button class="btn g" data-a="aprender">Guardar como aprendizado</button>
          <span class="sep-v"></span>
          ${!art.estado && !estado.novoPedido ? '<button class="btn" data-a="novo-pedido">Pedir artefato</button>' : ""}
          <a class="btn" href="${esc(a.link)}" target="_blank" rel="noopener">Abrir no ${ehMd ? "Movidesk" : "BootComp"}</a>
          <details class="mais"><summary class="btn">Mais ▾</summary><div class="mais-menu">
            <button class="btn" data-a="concluir">Concluir</button>
            <button class="btn" data-a="remover">Remover da Central</button>
          </div></details>
        </div>
      </div>
      <div class="conversa ${estado.conversaAberta ? "aberta" : ""}" id="painel-conversa">
        <div class="conv-cab">
          <div class="conv-tit"><b>Conversa</b><span>${canal === "artefatos" ? (ativoArt ? "Agente de artefatos trabalhando…" : "Relatórios e scripts no Studio") : "Dúvidas e ajustes deste atendimento"}</span></div>
          <button class="fechar" id="fechar-conversa" title="Fechar (Esc)">✕</button>
        </div>
        <div class="conv-abas">
          <span class="abas"><button class="aba ${canal === "linha" ? "on" : ""}" data-canal="linha">${esc(nomeLinha)}</button><button class="aba ${canal === "artefatos" ? "on" : ""}" data-canal="artefatos">Agente de artefatos${pendente ? ' <span class="ponto"></span>' : ""}</button></span>
        </div>
        <div class="fluxo" id="fluxo">
          ${msgs.map((m) => `<div class="msg ${m.autor === "voce" ? "voc" : m.autor === "artefatos" ? "art" : "age"}"><div class="who">${esc(quem(m))}</div>${linkar(esc(m.texto)).replace(/\n/g, "<br>")}${anexosDaMsg(a.id, m.anexos)}${m.alterou_resposta ? '<div class="marca-resp">✎ Resposta ao cliente atualizada</div>' : ""}</div>`).join("") ||
            `<div class="vazio conv-vazio"><div class="conv-vazio-ic">💬</div>${canal === "linha" ? "Pergunte ao agente sobre este atendimento: o que verificar, por que, ou peça outra versão da resposta." : art.estado ? "Sem mensagens ainda." : "Ainda não há pedido de artefato neste atendimento."}</div>`}
          ${canal === "artefatos" && ativoArt ? `<div class="note">${esc((a.progresso || []).slice(-1)[0] || "Agente de artefatos trabalhando")}…</div>` : ""}
        </div>
        ${pendentesHtml(a.id)}
        <div class="comando">
          <button class="anexar-ic" id="anexar" title="Anexar print, PDF ou texto (ou cole com Ctrl+V / arraste para cá)" ${canal === "artefatos" && (ativoArt || !art.estado) ? "disabled" : ""}>📎</button>
          <input type="file" id="anexo-arq" multiple hidden accept="${ACEITOS.join(",")}">
          <textarea id="pergunta" rows="2" ${canal === "artefatos" && (ativoArt || !art.estado) ? "disabled" : ""} placeholder="${canal === "linha" ? "Comando para o " + esc(nomeLinha) + " (Enter envia, Shift+Enter quebra a linha)" : ativoArt ? "Aguarde: o agente de artefatos está trabalhando" : !art.estado ? "Crie o pedido de artefato primeiro" : art.estado === "pergunta" ? "Responda ao agente de artefatos" : "Peça um ajuste ao agente de artefatos"}">${esc(comandoAtual)}</textarea>
          <button class="enviar-ic" id="enviar-comando" title="Enviar (Enter)" ${canal === "artefatos" && (ativoArt || !art.estado) ? "disabled" : ""}>➤</button>
        </div>
      </div>
    </div>
    ${a.erro_acao ? `<div class="alerta"><b>Falha no Movidesk:</b> ${esc(a.erro_acao)} ${a.acao_com_erro ? `<button class="btn" id="tentar" style="margin-left:8px">Tentar de novo</button>` : ""}</div>` : ""}
    ${a.cliente_respondeu ? '<div class="note">O cliente respondeu depois do último envio.</div>' : ""}
    ${pendente ? '<div class="note destaque">O agente de artefatos fez perguntas. <a id="ver-perguntas">Responder na conversa</a></div>' : ""}
    <div class="faixa-dados">
      <span><i>Cliente</i>${esc(a.solicitante || "—")}</span>
      <span><i>Entidade</i>${esc(a.entidade || "—")}</span>
      <span><i>Linha</i><select class="inp mini" id="trocar-linha">${Object.entries(LINHAS).map(([k, v]) => `<option value="${k}" ${k === a.linha ? "selected" : ""}>${esc(v.nome)}</option>`).join("")}</select></span>
      ${ehMd ? `<span><i>Fila</i>${esc(a.fila || "—")}</span><span><i>Status</i>${esc(a.status_externo || "—")}</span><span><i>Responsável</i>${esc(a.responsavel_externo || "—")}</span>` : ""}
    </div>
    <div class="att">
      <div class="box col-hist"><h4>Histórico do ${ehMd ? "ticket" : "chat"} <span class="muted" style="font-weight:400">${(a.historico || []).length} mensagens</span></h4>
        <div class="in hist">${(a.historico || []).length ? a.historico.map((h) => `<div class="msg ${msgCls(h)}"><div class="who">${esc(h.autor)} ${h.tipo === "interna" ? "· nota interna" : ""} ${h.data ? "· " + esc(h.data) : ""}</div>${esc(h.texto).replace(/\n/g, "<br>")}</div>`).join("") : `<div class="msg cli">${esc(a.descricao || "Sem histórico.")}</div>`}</div>
      </div>
      <div class="col-meio">
        <div class="box"><h4>Análise do ${esc(a.linha === "sem_linha" ? "agente" : "Agente " + l.nome)}</h4>
          <div class="in">
            ${a.etapa === "trabalhando" ? `<div class="note">O agente está trabalhando: ${esc((a.progresso || []).slice(-1)[0] || "na fila")}</div>` : ""}
            ${a.diagnostico ? `<div class="diag"><b>Diagnóstico.</b> ${esc(a.diagnostico).replace(/\n/g, "<br>")}</div>` : ""}
            ${(a.perguntas || []).map((q) => `<div class="pergunta">❓ ${esc(q)}</div>`).join("")}
            <div style="font-size:12.5px;font-weight:600;margin:6px 0">Resposta ao cliente <span class="muted" style="font-weight:400">— edite à vontade; a Central aprende com o que você enviar</span></div>
            ${estado.versaoAgente != null ? `<div class="note destaque">O agente gravou uma versão nova da resposta, mas você estava editando esta. <button class="btn mini" id="usar-versao-agente">Usar a versão do agente</button> <button class="btn mini" id="manter-minha">Manter a minha</button></div>` : ""}
            <textarea id="rascunho" data-id="${esc(a.id)}" data-base="${esc(a.rascunho || "")}" placeholder="${a.etapa === "novo" ? "Sem rascunho ainda. Use “Gerar rascunho” ou escreva a resposta." : ""}">${esc(rascunhoAtual ?? a.rascunho ?? "")}</textarea>
            ${(a.fontes || []).length ? `<div class="fontes-linha"><span class="muted">Fontes:</span> ${(a.fontes || []).map((f) => `<span class="fonte-chip">${fonteIc(f)} ${fonteTxt(f)}</span>`).join("")}</div>` : ""}
          </div>
        </div>
        ${cartaoArtefato(art, a)}
      </div>
    </div>`;
  const alternar = (abrir) => { estado.conversaAberta = abrir; $("#painel-conversa").classList.toggle("aberta", abrir); $("#abrir-conversa").classList.toggle("on", abrir); if (abrir) { const f = $("#fluxo"); f.scrollTop = f.scrollHeight; $("#pergunta").focus(); } };
  $("#abrir-conversa").onclick = () => alternar(!estado.conversaAberta);
  $("#fechar-conversa").onclick = () => alternar(false);
  if ($("#usar-versao-agente")) $("#usar-versao-agente").onclick = () => {
    const c = $("#rascunho"); c.value = estado.versaoAgente; c.dataset.base = estado.versaoAgente;
    estado.versaoAgente = null; carregarAtendimento();
  };
  if ($("#manter-minha")) $("#manter-minha").onclick = () => { estado.versaoAgente = null; carregarAtendimento(); };
  if ($("#ver-perguntas")) $("#ver-perguntas").onclick = () => { estado.canal = "artefatos"; estado.conversaAberta = true; carregarAtendimento(); };
  document.onkeydown = (e) => { if (e.key === "Escape" && estado.tela === "atendimento" && estado.conversaAberta) alternar(false); };
  $("#voltar").onclick = () => ir("painel");
  if ($("#tentar")) $("#tentar").onclick = () => acao(async () => { await api(`/api/acoes/${a.acao_com_erro}/tentar`, "POST"); acordarExtensao(); await carregarAtendimento(); }, "Nova tentativa na fila (retoma só o que faltou)");
  $("#trocar-linha").onchange = (e) => acao(() => api(`/api/atendimentos/${a.id}/linha`, "POST", { linha: e.target.value }), "Linha alterada");
  el.querySelectorAll("[data-canal]").forEach((b) => (b.onclick = () => { estado.canal = b.dataset.canal; carregarAtendimento(); }));
  const fluxo = $("#fluxo"); fluxo.scrollTop = fluxo.scrollHeight;
  const enviarComando = () => {
    const campo = $("#pergunta"); const texto = campo.value.trim();
    const lista = estado.anexosPendentes[a.id] || [];
    if ((!texto && !lista.length) || campo.disabled) return;
    campo.value = "";
    acao(async () => {
      await api(`/api/atendimentos/${a.id}/mensagem`, "POST", { texto, canal, anexos: lista.map((x) => ({ nome: x.nome, dados: x.dados })) });
      estado.anexosPendentes[a.id] = [];
      await carregarAtendimento();
    }, canal === "artefatos" ? "Enviado ao agente de artefatos" : "Enviado ao agente");
  };
  const juntar = async (arquivos) => {
    if ($("#pergunta").disabled) return;
    const erro = await adicionarAnexos(a.id, arquivos);
    if (erro) toast(erro, true);
    carregarAtendimento();
  };
  $("#anexar").onclick = () => $("#anexo-arq").click();
  $("#anexo-arq").onchange = (e) => juntar([...e.target.files]);
  $("#pergunta").onpaste = (e) => {
    const arquivos = [...(e.clipboardData?.files || [])];
    if (arquivos.length) { e.preventDefault(); juntar(arquivos); }
  };
  const painel = $("#painel-conversa");
  painel.ondragover = (e) => { e.preventDefault(); painel.classList.add("arrastando"); };
  painel.ondragleave = (e) => { if (!painel.contains(e.relatedTarget)) painel.classList.remove("arrastando"); };
  painel.ondrop = (e) => { e.preventDefault(); painel.classList.remove("arrastando"); juntar([...e.dataTransfer.files]); };
  el.querySelectorAll("[data-tirar]").forEach((b) => (b.onclick = () => {
    estado.anexosPendentes[a.id].splice(Number(b.dataset.tirar), 1); carregarAtendimento();
  }));
  $("#pergunta").onkeydown = (e) => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); enviarComando(); } };
  $("#enviar-comando").onclick = enviarComando;
  if ($("#enviar-artefato")) $("#enviar-artefato").onclick = () => enviarArtefato(a);
  if ($("#cancelar-pedido")) $("#cancelar-pedido").onclick = () => { estado.novoPedido = false; carregarAtendimento(); };
  el.querySelectorAll("[data-a]").forEach((b) => (b.onclick = () => botao(b.dataset.a, a)));
}

function linkar(t) { return t.replace(/(https?:\/\/[^\s<]+)/g, '<a href="$1" target="_blank" rel="noopener">$1</a>'); }

const SISTEMAS = ["contabil", "tesouraria", "compras", "patrimonio", "folha", "tributos", "procuradoria", "educacao", "saude", "almoxarifado", "contratos", "rh"];
const TIPOS_ART = { relatorio: "Relatório", script_leitura: "Script (só leitura)", script_grava: "Script que grava dados" };

function cartaoArtefato(art, a) {
  const estadoTxt = { sugerido: "Sugerido pelo agente da linha", na_fila: "Na fila do agente de artefatos", trabalhando: "Trabalhando no Studio", pergunta: "Aguardando sua resposta", concluido: "Entregue", erro: "Parou com erro" };
  if (!art.estado && !estado.novoPedido) return "";
  const p = art.pedido || { sistema: a.linha === "tesouraria" ? "tesouraria" : "contabil", entidade: a.entidade || "", tipo: "relatorio", titulo: "", requisitos: [], duvidas: [] };
  const editavel = !art.estado || art.estado === "sugerido";
  const cab = `<h4><span>Pedido de artefato</span><span class="estado-art ${esc(art.estado || "sugerido")}">${esc(estadoTxt[art.estado] || "Novo pedido")}</span></h4>`;
  if (editavel) {
    return `<div class="box artefato">${cab}<div class="in">
      <div class="note">Confira o pedido. Ao enviar, o agente de artefatos trabalha no Studio pelo navegador da Central e conversa com você ao lado.</div>
      <div class="form-art">
        <label>Título<input class="inp" id="art-titulo" value="${esc(p.titulo)}"></label>
        <label>Sistema<select class="inp" id="art-sistema">${SISTEMAS.map((x) => `<option ${x === p.sistema ? "selected" : ""}>${x}</option>`).join("")}</select></label>
        <label>Tipo<select class="inp" id="art-tipo">${Object.entries(TIPOS_ART).map(([k, v]) => `<option value="${k}" ${k === p.tipo ? "selected" : ""}>${v}</option>`).join("")}</select></label>
        <label>Entidade (como no Studio)<input class="inp" id="art-entidade" value="${esc(p.entidade)}"></label>
        <label class="largo">Requisitos (um por linha)<textarea id="art-requisitos" rows="4">${esc((p.requisitos || []).join("\n"))}</textarea></label>
        <label class="largo">Dúvidas a decidir (um por linha)<textarea id="art-duvidas" rows="3">${esc((p.duvidas || []).join("\n"))}</textarea></label>
        <label class="largo">Suas respostas e observações (opcional)<textarea id="art-obs" rows="2" placeholder="Ex.: os campos adicionais são Número Processo / Ano Processo do empenho."></textarea></label>
      </div>
      <div class="btns"><button class="btn p" id="enviar-artefato">Enviar ao agente de artefatos</button>${!art.estado ? '<button class="btn" id="cancelar-pedido">Cancelar</button>' : ""}</div>
    </div></div>`;
  }
  const arts = (art.artefatos || []).map((x) => `<div class="fonte"><span class="ic">▣</span><a href="${esc(x.link)}" target="_blank" rel="noopener">${esc(x.nome)}</a></div>`).join("");
  return `<div class="box artefato">${cab}<div class="in">
    <div style="font-weight:600;margin-bottom:4px">${esc(p.titulo)}</div>
    <div class="muted" style="font-size:12px;margin-bottom:8px">${esc(TIPOS_ART[p.tipo] || p.tipo)} · ${esc(p.sistema)}${p.entidade ? " · " + esc(p.entidade) : ""}</div>
    ${art.estado === "pergunta" ? '<div class="pergunta">O agente de artefatos tem perguntas: responda na conversa ao lado.</div>' : ""}
    ${art.estado === "erro" ? `<div class="alerta" style="margin:0 0 8px">${esc(art.mensagem || "Erro")}</div>` : ""}
    ${art.conferencia ? `<div class="diag"><b>Conferência.</b> ${esc(art.conferencia)}</div>` : ""}
    ${arts}
    ${art.pr_url ? `<div class="fonte"><span class="ic">⇄</span><a href="${esc(art.pr_url)}" target="_blank" rel="noopener">${esc(art.pr_url.includes("/pull/") ? "Pull request da demanda" : "Abrir o PR (link de comparação)")}</a></div>` : ""}
    ${art.branch ? `<div class="muted" style="font-size:12px">Branch: ${esc(art.branch)}</div>` : ""}
    ${art.estado === "erro" ? '<div class="btns"><button class="btn" data-a="art-continuar">Mandar continuar</button></div>' : ""}
  </div></div>`;
}

function enviarArtefato(a) {
  const linhas = (id) => $(id).value.split("\n").map((x) => x.trim()).filter(Boolean);
  const pedido = { titulo: $("#art-titulo").value.trim(), sistema: $("#art-sistema").value, tipo: $("#art-tipo").value,
    entidade: $("#art-entidade").value.trim(), requisitos: linhas("#art-requisitos"), duvidas: linhas("#art-duvidas") };
  if (!pedido.titulo || !pedido.requisitos.length) return toast("Preencha o título e pelo menos um requisito.");
  if (pedido.tipo === "script_grava" && !confirm("Script que grava dados: o agente só executa a SIMULAÇÃO no cliente e deixa o script real para você executar. Enviar?")) return;
  return acao(async () => {
    await api(`/api/atendimentos/${a.id}/artefato`, "POST", { pedido, mensagem: $("#art-obs").value.trim() });
    estado.novoPedido = false; estado.canal = "artefatos"; estado.canalDe = a.id; await carregarAtendimento();
  }, "Pedido enviado ao agente de artefatos");
}

async function botao(qual, a) {
  if (qual === "novo-pedido") { estado.novoPedido = true; return carregarAtendimento(); }
  if (qual === "art-continuar") return acao(async () => { await api(`/api/atendimentos/${a.id}/artefato`, "POST", { mensagem: "Continuar de onde parou." }); estado.canal = "artefatos"; await carregarAtendimento(); }, "O agente de artefatos vai continuar");
  const texto = $("#rascunho").value.trim();
  const base = `/api/atendimentos/${a.id}`;
  const precisaTexto = () => { if (!texto) throw new Error("Escreva a resposta antes."); };
  if (qual === "enviar") {
    if (!confirm(`Enviar esta resposta ao cliente no Movidesk #${a.numero}?\nO status vai para “Aguardando cliente”.`)) return;
    return acao(async () => { precisaTexto(); await api(base + "/enviar", "POST", { texto }); acordarExtensao(); ir("painel"); }, "Resposta na fila de envio ao Movidesk");
  }
  if (qual === "copiar") {
    return acao(async () => { precisaTexto(); await navigator.clipboard.writeText(texto); await api(base + "/enviar", "POST", { texto }); ir("painel"); }, "Resposta copiada: cole no BootComp");
  }
  if (qual === "salvar") return acao(async () => { precisaTexto(); await api(base + "/salvar", "POST", { texto }); ir("painel"); }, "Salvo e guardado na base");
  if (qual === "ajuste") {
    const pedido = prompt("O que o agente deve mudar na resposta?");
    if (!pedido) return;
    return acao(async () => { await api(base + "/ajuste", "POST", { pedido, texto }); await carregarAtendimento(); }, "Pedido de ajuste enviado ao agente");
  }
  if (qual === "aprender") return acao(async () => { precisaTexto(); await api(base + "/aprender", "POST", { texto }); }, "Guardado na base de conhecimento");
  if (qual === "gerar") return acao(async () => { const r = await api(base + "/gerar", "POST"); await carregarAtendimento(); toast(r.caminho === "base" ? "Rascunho pronto pela base" : "Pedido enviado ao agente"); });
  if (qual === "concluir") return acao(async () => { await api(base + "/concluir", "POST"); ir("painel"); }, "Atendimento concluído na Central (o ticket não foi alterado)");
  if (qual === "remover") {
    if (!confirm("Remover este atendimento da Central? O ticket no Movidesk/BootComp não é alterado.")) return;
    return acao(async () => { await api(base, "DELETE"); ir("painel"); }, "Removido da Central");
  }
}

function acordarExtensao() {
  const id = estado.config && estado.config.ext_id;
  try { if (id && window.chrome && chrome.runtime && chrome.runtime.sendMessage) chrome.runtime.sendMessage(id, { tipo: "acordar" }, () => void chrome.runtime.lastError); } catch (e) { /* extensão ausente */ }
}

// ---------- agentes ----------
async function carregarAgentes() {
  let ags = [];
  try { ags = await api("/api/agentes"); } catch (e) { return toast(e.message, true); }
  $("#lista-agentes").innerHTML = ags.map((g) => {
    const l = linha(g.linha), m = g.metricas || {};
    return `<div class="acard" style="border-top-color:${l.cor}">
      <div class="hd"><div class="big" style="background:${l.cor}">${esc(l.sigla)}</div><div><h3>${esc(g.nome)}</h3><div class="sub">Linha ${esc(g.nome_linha)}${["contabil", "tesouraria", "planejamento"].includes(g.linha) ? " · rascunho automático" : " · rascunho sob pedido"}</div></div></div>
      <div class="stats">
        <div class="stat"><b>${esc(m.resolvidos ?? 0)}</b><span>Resolvidos</span></div>
        <div class="stat"><b>${m.sem_correcao_pct == null ? "—" : esc(m.sem_correcao_pct) + "%"}</b><span>Enviados sem correção</span></div>
        <div class="stat"><b>${m.minutos_ate_rascunho == null ? "—" : esc(m.minutos_ate_rascunho) + " min"}</b><span>Até o rascunho</span></div>
      </div>
      <div class="skills"><div class="lbl">Habilidades</div>${(g.habilidades || []).map((h) => `<span class="pill">${esc(h)}</span>`).join("")}</div>
      <details style="margin-top:10px"><summary class="muted" style="cursor:pointer;font-size:12.5px">Ver instruções do agente</summary><pre style="white-space:pre-wrap;font-size:12px;background:#f6f8fb;border-radius:8px;padding:10px">${esc(g.instrucoes)}</pre></details>
    </div>`;
  }).join("");
}

// ---------- base de conhecimento ----------
$("#filtros-base").addEventListener("click", (e) => {
  const c = e.target.closest(".chip"); if (!c) return;
  if ("blinha" in c.dataset) { estado.baseLinha = c.dataset.blinha; document.querySelectorAll("[data-blinha]").forEach((x) => x.classList.toggle("on", x === c)); }
  if ("revisar" in c.dataset) { estado.baseRevisar = !estado.baseRevisar; c.classList.toggle("on", estado.baseRevisar); }
  carregarBase();
});

async function carregarBase() {
  let casos = [];
  const q = new URLSearchParams({ linha: estado.baseLinha, revisar: estado.baseRevisar ? "true" : "false" });
  try { casos = await api("/api/casos?" + q); } catch (e) { return toast(e.message, true); }
  const cf = (c) => (c >= 0.7 ? "a" : c >= 0.5 ? "m" : "b");
  $("#lista-casos").innerHTML = casos.map((c) => `<tr style="${c.ativo ? "" : "opacity:.5"}">
    <td><span class="linhacor" style="background:${linha(c.linha).cor}"></span>${esc(c.linha_nome)}</td>
    <td>${esc(c.problema).slice(0, 400)}</td><td>${esc(c.solucao).slice(0, 500).replace(/\n/g, "<br>")}</td>
    <td>${esc(ORIGEM_CASO[c.origem] || c.origem)}<div class="muted" style="font-size:11.5px">${c.usos} usos · ${c.aprovacoes} aprov. · ${c.correcoes} corr.</div></td>
    <td><span class="cf ${cf(c.confianca)}">${Math.round(c.confianca * 100)}%</span></td>
    <td style="white-space:nowrap"><button class="btn" data-c="editar" data-id="${c.id}">Editar</button>
      <button class="btn" data-c="ativo" data-id="${c.id}" data-ativo="${c.ativo}">${c.ativo ? "Desativar" : "Ativar"}</button>
      <button class="btn" data-c="apagar" data-id="${c.id}">Apagar</button></td></tr>`).join("") ||
    '<tr><td colspan="6" class="vazio">Nenhum caso ainda. Os casos nascem do que você envia ou salva nos atendimentos.</td></tr>';
  $("#lista-casos").querySelectorAll("[data-c]").forEach((b) => (b.onclick = () => botaoCaso(b, casos.find((c) => String(c.id) === b.dataset.id))));
}

function botaoCaso(b, c) {
  if (b.dataset.c === "editar") {
    estado.casoEditando = c.id;
    $("#caso-linha").value = c.linha; $("#caso-problema").value = c.problema; $("#caso-solucao").value = c.solucao;
    $("#form-caso-titulo").textContent = `Editar caso #${c.id}`; $("#caso-cancelar").style.display = "";
    window.scrollTo({ top: 0, behavior: "smooth" });
  }
  if (b.dataset.c === "ativo") acao(async () => { await api(`/api/casos/${c.id}`, "PUT", { ativo: !c.ativo }); carregarBase(); });
  if (b.dataset.c === "apagar" && confirm(`Apagar o caso #${c.id}? Não dá para desfazer.`)) acao(async () => { await api(`/api/casos/${c.id}`, "DELETE"); carregarBase(); }, "Caso apagado");
}

function limparFormCaso() {
  estado.casoEditando = null; $("#caso-problema").value = ""; $("#caso-solucao").value = "";
  $("#form-caso-titulo").textContent = "Escrever caso"; $("#caso-cancelar").style.display = "none";
}
$("#caso-cancelar").onclick = limparFormCaso;
$("#caso-salvar").onclick = () => acao(async () => {
  const corpo = { linha: $("#caso-linha").value, problema: $("#caso-problema").value.trim(), solucao: $("#caso-solucao").value.trim() };
  if (!corpo.problema || !corpo.solucao) throw new Error("Preencha problema e solução.");
  if (estado.casoEditando) await api(`/api/casos/${estado.casoEditando}`, "PUT", corpo); else await api("/api/casos", "POST", corpo);
  limparFormCaso(); carregarBase();
}, "Caso salvo (dados pessoais retirados)");

// ---------- configurações ----------
async function carregarConfig() {
  let c, s;
  try { [c, s] = await Promise.all([api("/api/config"), api("/api/status")]); } catch (e) { return toast(e.message, true); }
  estado.config = c;
  $("#tela-config").innerHTML = `
    <div class="card-box"><h3>Movidesk</h3><div class="form">
      <label>Filas (visão:nome, separadas por vírgula)</label><input type="text" id="cf-filas" value="${esc(c.filas)}">
      <label>Seu nome no Movidesk</label><input type="text" id="cf-nome" value="${esc(c.meu_nome_movidesk)}">
      <label>Horário de leitura</label><input type="text" id="cf-horario" value="${esc(c.horario)}">
      <label>Dias (1 = segunda)</label><input type="text" id="cf-dias" value="${esc(c.dias)}">
      <label>Ler a cada (minutos)</label><input type="number" min="1" id="cf-intervalo" value="${esc(c.intervalo_min)}">
      <label>Ações automáticas</label><label style="color:var(--text)"><input type="checkbox" id="cf-acoes" ${c.acoes_automaticas ? "checked" : ""}> Aplicar a macro de atribuir e mudar o status quando o agente pega o ticket</label>
      <span></span><div class="btns" style="margin:0"><button class="btn p" id="cf-salvar">Salvar</button></div>
    </div></div>
    <div class="card-box"><h3>Extensão do Chrome e agente local</h3><div class="form">
      <label>Chave da Central</label><div><code class="chave" id="cf-chave">${esc(c.chave)}</code> <button class="btn" id="cf-copiar">Copiar</button></div>
      <label>ID da extensão</label><input type="text" id="cf-ext" placeholder="aparece em chrome://extensions" value="${esc(c.ext_id)}">
      <label>Modelo do Claude</label><span>${esc(c.modelo)} <span class="muted">(muda no arquivo .env, CLAUDE_MODELO)</span></span>
    </div></div>
    <div class="card-box"><h3>Estado</h3><div class="kv" style="grid-template-columns:200px 1fr">
      <span>Movidesk</span><span>${s.movidesk.conectada ? (s.movidesk.sessao_expirada ? "Sessão expirada" : "Conectado") : "Extensão desconectada"} ${s.movidesk.ultima_leitura ? "· última leitura " + new Date(s.movidesk.ultima_leitura * 1000).toLocaleTimeString("pt-BR") : ""}</span>
      <span>Erro</span><span>${esc(s.movidesk.erro || "—")}</span>
      <span>BootComp</span><span>${s.bootcomp.ultimo_contato ? "última leitura " + new Date(s.bootcomp.ultimo_contato * 1000).toLocaleTimeString("pt-BR") : "sem leitura"} ${esc(s.bootcomp.erro || "")}</span>
      <span>Agente local (Claude Code)</span><span>${s.motor.conectado ? "Conectado" : "Desligado"} · ${s.motor.pendentes} na fila ${s.motor.pausado_ate ? "· pausado (limite do plano) até " + new Date(s.motor.pausado_ate).toLocaleTimeString("pt-BR") : ""}</span>
    </div></div>`;
  $("#cf-copiar").onclick = () => acao(() => navigator.clipboard.writeText(c.chave), "Chave copiada");
  $("#cf-salvar").onclick = () => acao(async () => {
    estado.config = await api("/api/config", "PUT", { filas: $("#cf-filas").value, meu_nome_movidesk: $("#cf-nome").value,
      horario: $("#cf-horario").value, dias: $("#cf-dias").value, intervalo_min: Number($("#cf-intervalo").value) || 2,
      acoes_automaticas: $("#cf-acoes").checked, ext_id: $("#cf-ext").value.trim() });
  }, "Configurações salvas");
}

// ---------- conexões (barra lateral) ----------
function ponto(id, cor, texto) { $("#dot-" + id).style.background = cor; $("#txt-" + id).textContent = texto; $("#txt-" + id).parentElement.title = texto; }

async function atualizarStatus() {
  try {
    const s = await api("/api/status");
    const md = s.movidesk;
    if (!md.conectada) ponto("md", "var(--bad)", "Movidesk: extensão desconectada");
    else if (md.sessao_expirada) ponto("md", "var(--bad)", "Movidesk: sessão expirada");
    else if (md.erro) ponto("md", "var(--warn)", "Movidesk: " + md.erro.slice(0, 40));
    else ponto("md", "var(--ok)", "Movidesk" + (md.ultima_leitura ? " · " + new Date(md.ultima_leitura * 1000).toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" }) : ""));
    const bcIdade = s.bootcomp.ultimo_contato ? Date.now() / 1000 - s.bootcomp.ultimo_contato : Infinity;
    ponto("bc", s.bootcomp.erro ? "var(--warn)" : bcIdade < 300 ? "var(--ok)" : "#64748b", s.bootcomp.erro ? "BootComp: " + s.bootcomp.erro.slice(0, 30) : bcIdade < 300 ? "BootComp" : "BootComp: aba fechada");
    const m = s.motor;
    if (m.pausado_ate) ponto("cl", "var(--warn)", "Claude: limite do plano");
    else ponto("cl", m.conectado ? "var(--ok)" : "var(--bad)", m.conectado ? `Claude Code${m.pendentes ? " · " + m.pendentes + " na fila" : ""}` : "Claude: agente desligado");
  } catch (e) {
    ["md", "bc", "cl"].forEach((k) => ponto(k, "var(--bad)", "Central fora do ar"));
  }
}
$("#verificar").onclick = () => acao(() => api("/api/verificar-agora", "POST"), "Leitura do Movidesk pedida");

// ---------- notificações ----------
function pedirPermissao() {
  if ("Notification" in window && Notification.permission === "default") Notification.requestPermission();
}
document.addEventListener("click", pedirPermissao, { once: true });

function notificar(d, oque = "rascunho pronto para revisar") {
  if (!("Notification" in window) || Notification.permission !== "granted") return;
  const n = new Notification(`${d.origem === "bootcomp" ? "BootComp" : "#" + d.numero} · ${linha(d.linha).nome}: ${oque}`, { body: d.titulo || "", tag: "central-" + d.id });
  n.onclick = () => { window.focus(); ir("atendimento", d.id); n.close(); };
}

// ---------- tempo real ----------
let recarga = null;
function recarregar() {
  clearTimeout(recarga);
  recarga = setTimeout(() => {
    if (estado.tela === "painel") carregarPainel();
    else if (estado.tela === "atendimento") carregarAtendimento();
  }, 300);
}

function conectarWs() {
  const ws = new WebSocket((location.protocol === "https:" ? "wss://" : "ws://") + location.host + "/ws");
  ws.onmessage = (e) => {
    let m; try { m = JSON.parse(e.data); } catch { return; }
    if (m.evento === "rascunho_pronto") notificar(m.dados || {});
    if (m.evento === "artefato") notificar(m.dados || {}, "agente de artefatos respondeu");
    if (m.evento === "status" || m.evento === "motor") atualizarStatus();
    if (m.evento === "andamento" && estado.tela === "atendimento" && m.dados && m.dados.id !== estado.aberto) return;
    recarregar();
  };
  ws.onclose = () => setTimeout(conectarWs, 3000);
}

// ---------- início ----------
(async function iniciar() {
  try { estado.config = await api("/api/config"); } catch (e) { /* segue sem */ }
  atualizarStatus();
  setInterval(atualizarStatus, 15000);
  setInterval(() => { if (estado.tela === "painel") carregarPainel(); }, 60000);
  conectarWs();
  abrirPeloEndereco(true);
  window.addEventListener("hashchange", abrirPeloEndereco);
})();

function abrirPeloEndereco(primeiraVez = false) {
  const h = location.hash.slice(1);
  if (h.startsWith("a/")) { if (primeiraVez || estado.aberto !== h.slice(2)) ir("atendimento", h.slice(2)); }
  else if (primeiraVez || h !== estado.tela) ir(TITULOS[h] ? h : "painel");
}
