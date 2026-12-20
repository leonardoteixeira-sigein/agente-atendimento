# Central de Atendimentos — Plano de construção do piloto

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Central local que junta tickets do Movidesk e chats do BootComp num painel, prepara rascunhos com agentes por linha (motor = Claude Code do usuário), executa as ações aprovadas no Movidesk e aprende com o que o atendente envia.

**Architecture:** Servidor FastAPI + SQLite em `127.0.0.1:8000` com a tela estática. Uma extensão do Chrome é o transporte para o Movidesk (executa pedidos HTTP com a sessão do usuário) e o leitor do BootComp (aba aberta). Um agente local em Python pega pacotes JSON da Central, roda `claude -p` e devolve o resultado JSON.

**Tech Stack:** Python 3.11 (`py`), FastAPI, Uvicorn, SQLAlchemy 2, python-dotenv, pytest + httpx; HTML/CSS/JS sem compilação; Chrome Manifest V3; Claude Code CLI.

**Spec:** `docs/superpowers/specs/2026-12-20-central-atendimentos-design.md` (ler junto). Maquete visual: `docs/maquetes/central-v1.html`. Projeto antigo (fonte para copiar): `C:\GitHub\sigeinbr\Projeto antigo` (= `ANTIGO` abaixo).

## Global Constraints

- Vocabulário: atendimento, agente, linha, caso, base de conhecimento. Proibido na UI e no código novo: taberna, missão, personagem, grimório, XP, nível, casa, aura.
- Linhas: `contabil`, `tesouraria`, `planejamento`, `prestacao`, `sem_linha`. Rascunho automático só para `contabil`, `tesouraria`, `planejamento`.
- Etapas do atendimento: `novo`, `trabalhando`, `revisao`, `aguardando_cliente`, `concluido`.
- Nunca resolver, fechar ou cancelar ticket. Resposta ao cliente só pelo clique “Enviar ao cliente”.
- Primeira leitura do Movidesk (nenhum atendimento `movidesk` no banco): só cria atendimentos; nenhuma macro, status, rascunho.
- Movidesk: macros `ATRIBUIR PRA MIM E INICIAR ATENDIMENTO` / `ATRIBUIR PRA MIM E ENCAMINHAR PARA A FILA`; status `Em atendimento` (`235758,0,1`), `Aguardando cliente` (`81611,60323,2`), `Na fila` (`235776,0,1`); filas `715347:Contábil - Fila de atendimento,1037853:Leonardo Fonseca`; horário `08:30-12:00,13:00-17:30`, dias `1-5`, fuso `America/Sao_Paulo`; intervalo padrão 2 min.
- Tudo que vira caso passa por `lgpd.anonimizar`.
- Servidor escuta só em `127.0.0.1`. Extensão e agente local se autenticam com `Authorization: Bearer <chave>` (chave em `dados/chave.txt`, gerada na primeira subida).
- Motor: só `claude -p` (plano do usuário). Nunca SDK/API da Anthropic. Ferramentas permitidas ao Claude: `Read,Grep,Glob,WebFetch`; sempre `--strict-mcp-config`; modelo configurável (`CLAUDE_MODELO`, padrão `sonnet`).
- **Regra do JSON (spec 7.3a):** toda chamada de agente usa `--json-schema` com o contrato de `agentes/contrato.schema.json`; toda instrução de agente recebe `agentes/_regras.md`; a Central valida com `jsonschema` antes de aceitar.
- Comandos Python sempre com `.venv\Scripts\python` (o `python` do PATH é o atalho da Store).
- Sem git no projeto (não há repositório): no lugar de commit, cada task termina com `pytest` verde.

## Review Focus

1. **Sessão do Movidesk caída** (redirect para login / 401 / 403): a Central deve marcar a ponte “sessão expirada” em vermelho e não apagar nem concluir atendimentos. → teste na Task 4 e Task 6.
2. **Ticket que some numa leitura e volta na seguinte** (paginação/instabilidade): não pode virar atendimento novo nem perder rascunho. → teste na Task 4.
3. **Saída do Claude que não é JSON** (texto antes/depois, cercas ```json, JSON quebrado): o agente local extrai o objeto; se impossível, o atendimento vai para `revisao` com erro legível. → teste na Task 8.
4. **Ação no Movidesk que falha no meio** (macro aplicada, status não): o atendimento mostra `erro_acao` e não reaplica a macro (uma macro por ticket). → teste na Task 6.
5. **Limite do plano do Claude atingido**: motor pausado, pacotes ficam pendentes, casos de confiança alta continuam saindo pela base. → teste na Task 7 e Task 8.

---

## Estrutura de arquivos

```
central/                 pacote Python
  config.py              Config (dataclass) lida de .env + tabela de ajustes
  banco.py               engine SQLite (dados/central.db), SessionLocal, criar_tabelas()
  modelos.py             Atendimento, Mensagem, Caso, Pacote, AcaoMovidesk, Ajuste
  texto.py               normalizar, tokens, SINONIMOS (de ANTIGO motor.py/grimorio.py)
  lgpd.py                cópia de ANTIGO/app/lgpd.py (só a parte pura: anonimizar, tem_dado_pessoal)
  triagem.py             linha_de(), dificuldade()
  central_ajuda.py       carrega central/conhecimento em trechos; buscar_trechos()
  casos.py               buscar_casos(), aprender(), ajustar_confianca()
  movidesk.py            normalizar ticket, ler_filas, acoes_lista (histórico), no_horario
  coleta.py              processar_movidesk(), processar_bootcomp()
  ponte.py               fila de pedidos HTTP para a extensão (Ponte)
  acoes_movidesk.py      adaptação de ANTIGO acoes_movidesk.py com transporte = Ponte
  regras.py              ações automáticas (macro/status) e espelho de status
  trabalho.py            despachar(), montar_pacote(), receber_resultado()
  agentes.py             4 perfis (agentes/*.md) e métricas
  tempo_real.py          WebSocket: avisar(evento, dados)
  monitor.py             thread: coleta periódica + executor de ações
  main.py                FastAPI: rotas, /ws, estáticos
  conhecimento/          cópia de ANTIGO/app/conhecimento
agentes/                 contabil.md tesouraria.md planejamento.md prestacao.md (instruções)
static/                  index.html, estilo.css, app.js
extensao/                manifest.json, background.js, bootcomp.js, popup.html, popup.js
agente_local/agente.py   laço: pega pacote → claude -p → devolve resultado
tests/                   test_*.py
requirements.txt  requirements-dev.txt  .env.example  instalar.cmd  iniciar.cmd  LEIA-ME.md
dados/                   (gerado) central.db, chave.txt, sessoes/
```

---

### Task 1: Esqueleto, configuração e banco

**Files:** Create `requirements.txt`, `requirements-dev.txt`, `.env.example`, `instalar.cmd`, `iniciar.cmd`, `central/__init__.py`, `central/config.py`, `central/banco.py`, `central/modelos.py`, `central/main.py`; Test `tests/conftest.py`, `tests/test_basico.py`

**Interfaces — Produces:**
- `config.carregar() -> Config` com campos: `filas: list[tuple[str,str]]`, `horario: str`, `dias: str`, `intervalo_min: int=2`, `movidesk_url="https://atendimentocloud.movidesk.com"`, `meu_nome_movidesk="Leonardo Fonseca"`, `macro_iniciar`, `macro_encaminhar`, `status_ids: dict[str,str]` (`atendimento|aguardando|fila`), `acoes_automaticas: bool=True`, `claude_caminho: str` (padrão `%USERPROFILE%\.local\bin\claude.exe`), `pasta_dados: Path`.
- `config.chave() -> str` (lê/gera `dados/chave.txt`, `secrets.token_urlsafe(24)`).
- `banco.SessionLocal`, `banco.criar_tabelas()`, `banco.usar_banco(url)` (testes usam `sqlite://` em memória com `StaticPool`).
- `modelos.Atendimento`: `id` (uuid str), `origem` (`movidesk|bootcomp`), `chave_externa` (nº do ticket ou id do chat; único com origem), `movidesk_id`, `titulo`, `descricao`, `solicitante`, `entidade`, `categoria`, `fila`, `filas` (JSON), `urgencia`, `prazo`, `status_externo`, `responsavel_externo`, `ultima_acao_data`, `linha`, `dificuldade` (int), `etapa`, `historico` (JSON `[{id,data,autor,tipo('cliente'|'atendente'|'interna'|'sistema'),texto}]`), `diagnostico`, `rascunho`, `confianca`, `fontes` (JSON), `perguntas` (JSON), `caso_usado_id`, `sessao_claude`, `cliente_respondeu` (bool), `saiu_da_fila` (bool), `removido` (bool), `macro_aplicada` (bool), `erro_acao`, `texto_enviado`, `progresso` (JSON lista de passos), `criado_em`, `atualizado_em`, `concluido_em`.
- `modelos.Mensagem(atendimento_id, autor 'voce'|'agente', texto, criado_em)`.
- `modelos.Caso(id int, linha, problema, solucao, origem 'enviado'|'correcao'|'manual'|'licao', confianca float, usos int, aprovacoes int, correcoes int, ativo bool, atendimento_ref, criado_em, atualizado_em)`.
- `modelos.Pacote(id uuid, atendimento_id, tipo 'novo'|'ajuste'|'conversa'|'licao', estado 'pendente'|'pego'|'feito'|'erro', conteudo JSON, resultado JSON, criado_em, pego_em, feito_em)`.
- `modelos.AcaoMovidesk(id int, atendimento_id, tipo 'macro_iniciar'|'macro_encaminhar'|'status'|'responder', parametros JSON, estado 'pendente'|'feito'|'erro', erro, criado_em, feito_em)`.
- `modelos.Ajuste(chave str pk, valor JSON)` para o que a tela de Configurações muda.
- `main.app` com `GET /api/status -> {"versao":"0.1","movidesk":{...},"bootcomp":{...},"motor":{...}}`.

- [ ] **Step 1:** `requirements.txt`: `fastapi>=0.115`, `uvicorn[standard]>=0.30`, `sqlalchemy>=2.0`, `python-dotenv>=1.0`, `tzdata`, `jsonschema>=4`. `requirements-dev.txt`: `-r requirements.txt`, `pytest>=8`, `httpx>=0.27`. `instalar.cmd`: `py -3.11 -m venv .venv` + `.venv\Scripts\python -m pip install -r requirements-dev.txt`. `iniciar.cmd`: sobe `uvicorn central.main:app --host 127.0.0.1 --port 8000` e, em outra janela, `.venv\Scripts\python agente_local\agente.py`.
- [ ] **Step 2:** Rodar `instalar.cmd`. Esperado: `.venv` criado, pip termina sem erro.
- [ ] **Step 3: teste que falha** `tests/test_basico.py`:
  - `test_status_responde`: `TestClient(app).get("/api/status").status_code == 200` e `"motor" in json`.
  - `test_chave_persistente`: duas chamadas a `config.chave()` com `pasta_dados=tmp_path` devolvem o mesmo valor, `len >= 24`.
  - `test_atendimento_unico_por_origem`: inserir dois `Atendimento(origem="movidesk", chave_externa="1")` levanta `IntegrityError`.
- [ ] **Step 4:** `.venv\Scripts\python -m pytest tests/test_basico.py -v` → FAIL (módulos inexistentes).
- [ ] **Step 5:** Implementar `config.py`, `banco.py`, `modelos.py`, `main.py` (status com valores fixos por enquanto). `conftest.py` fornece fixture `db` (sessão em memória) e `cliente` (TestClient com banco em memória e `pasta_dados=tmp_path`).
- [ ] **Step 6:** pytest → PASS.

### Task 2: Texto, LGPD e triagem

**Files:** Create `central/texto.py`, `central/lgpd.py`, `central/triagem.py`; Test `tests/test_texto_triagem.py`

**Interfaces — Produces:**
- `texto.normalizar(s) -> str` (sem acento, minúsculas), `texto.tokens(s) -> list[str]` (radicais, sem palavras vazias, aplica `SINONIMOS`), copiados de `ANTIGO/app/motor.py` (`SINONIMOS`, `_radical`, `codigos`, `tokens`) e `ANTIGO/app/grimorio.py` (`normalizar`, `PARADAS`) sem dependência de banco.
- `lgpd.anonimizar(texto, nomes=None, cliente="[nome]") -> str`, `lgpd.tem_dado_pessoal(texto) -> bool`: cópia de `ANTIGO/app/lgpd.py` até a linha 105 (sem `nomes_do_caso`, `instalar_guardas`, `limpar_banco`).
- `triagem.linha_de(titulo, categoria, descricao, fila) -> str`: pontua palavras por linha; empate ou zero → `sem_linha`. Termos (normalizados, por prefixo):
  - contabil: `empenh, liquid, reserva, bloquei, dotac, restos a pagar, balancete, escritur, lancament, encerrament, pcasp, natureza, anexo, estorn, contabil`
  - tesouraria: `pagament, conciliac, cnab, remessa, retorno, obn, banc, bordero, transferenc, extrato, tesourar, despesa extra, baixa`
  - planejamento: `ppa, ldo, loa, credito adicional, suplementac, pecas, virada, planejament, programa, metas`
  - prestacao: `sfinge, sim-am, siope, siops, reinf, siconfi, tce, prestac`
  - categoria que contém o nome da linha soma 3.
- `triagem.dificuldade(titulo, categoria, descricao) -> int` (1–5): cópia de `ANTIGO/app/avaliacao.py::dificuldade_por_regra` devolvendo só o número.
- `triagem.LINHAS_AUTOMATICAS = {"contabil","tesouraria","planejamento"}`.

- [ ] **Step 1: testes que falham:**
  - `test_anonimiza_cpf_email`: `"CPF 123.456.789-09 e joao@x.com"` → resultado não contém `123.456` nem `joao@`.
  - `test_mantem_conta_pcasp`: `"conta 1.1.1.1.1.01.00"` sai igual.
  - `test_linha_contabil`: `linha_de("Erro ao estornar empenho", "", "liquidação parcial", "")=="contabil"`.
  - `test_linha_tesouraria`: `linha_de("Retorno CNAB240 não baixa", "", "", "")=="tesouraria"`.
  - `test_linha_prestacao`: `linha_de("e-Sfinge recusando", "", "", "")=="prestacao"`.
  - `test_sem_linha`: `linha_de("Bom dia", "", "preciso de ajuda", "")=="sem_linha"`.
  - `test_sinonimo`: `set(tokens("RP")) <= set(tokens("restos a pagar"))` (o sinônimo vira o mesmo termo).
- [ ] **Step 2:** pytest → FAIL. **Step 3:** implementar. **Step 4:** pytest → PASS.

### Task 3: Base de conhecimento (central de ajuda + casos)

**Files:** Create `central/central_ajuda.py`, `central/casos.py`; copy `ANTIGO/app/conhecimento/` → `central/conhecimento/`; Test `tests/test_casos.py`

**Interfaces:**
- Consumes: `texto.tokens`, `lgpd.anonimizar`, `modelos.Caso`.
- Produces:
  - `central_ajuda.trechos() -> list[dict]` `{titulo, texto, origem, linhas:set[str]}`: divide cada `.md` em `##`/`###`; linhas pela pasta (`contabil`, `tesouraria`, `planejamento`, `prestacao-de-contas`→`prestacao`, `artefatos/contabil`, `artefatos/tesouraria`; `artefatos/geral` e `atendimentos` → todas). Cache em memória.
  - `central_ajuda.buscar_trechos(texto, linha, n=4) -> list[dict]` (BM25 sobre `tokens`, só trechos da linha).
  - `casos.buscar_casos(db, texto, linha, n=3) -> list[dict]` `{id, problema, solucao, confianca, similaridade, nivel}`; `similaridade` = soma do idf dos tokens em comum / soma do idf dos tokens da pergunta (como `ANTIGO/app/decisoes.py::_similaridade`); `nivel`: `alta` se `similaridade>=0.42 and confianca>=0.6`, `media` se `similaridade>=0.22`, senão não entra. Só casos `ativo` da linha.
  - `casos.aprender(db, atendimento, texto_enviado, nomes:list[str]) -> Caso`: se `caso_usado_id` e `difflib.SequenceMatcher(rascunho, enviado).ratio()>=0.9` → `aprovacoes+=1`, `confianca=min(1, c+0.1)`, `usos+=1`; senão cria `Caso(origem='enviado' ou 'correcao' quando havia rascunho e mudou, confianca=0.5)` e, se havia caso usado, `correcoes+=1`, `confianca=max(0.1, c-0.15)`. `problema = anonimizar(titulo + "\n" + primeira msg do cliente)[:1500]`; `solucao = anonimizar(texto sem saudação/despedida)[:4000]` (regex de `ANTIGO/app/mecanico.py::_SAUDACAO/_DESPEDIDA`).
  - `casos.rascunho_do_caso(caso, atendimento) -> str`: “Olá!\n\n” + solução + “\n\nQualquer dúvida, estamos à disposição.”

- [ ] **Step 1: testes que falham:**
  - `test_trechos_carregam`: `len(trechos())>50` e algum com `"tesouraria" in linhas`.
  - `test_buscar_trecho_cnab`: `buscar_trechos("remessa CNAB240 rejeitada", "tesouraria")[0]["origem"]` contém `tesouraria`.
  - `test_aprender_cria_caso_sem_dados_pessoais`: atendimento com histórico `"Meu CPF 123.456.789-09, saldo bloqueado após anular reserva"` → caso criado, `"123.456" not in caso.problema`.
  - `test_caso_alta_apos_aprovacoes`: caso criado e aprovado sem mudança duas vezes (0.5→0.6→0.7) → `buscar_casos(db, mesmo problema, linha)[0]["nivel"]=="alta"`.
  - `test_correcao_baixa_confianca`: caso 0.7 usado, enviado muito diferente → caso usado fica 0.55 e nasce outro com `origem=="correcao"`.
  - `test_outra_linha_nao_aparece`: caso de `tesouraria` não volta em busca de `contabil`.
- [ ] **Step 2:** FAIL. **Step 3:** implementar. **Step 4:** PASS.

### Task 4: Movidesk — normalização e coleta

**Files:** Create `central/movidesk.py`, `central/coleta.py` (parte Movidesk); Test `tests/test_coleta_movidesk.py`

**Interfaces:**
- Produces:
  - `movidesk.normalizar(item, fila) -> dict` (mesmos campos de `ANTIGO/app/movidesk.py::normalizar`, como dict), `movidesk.extrair_json(texto)`, `movidesk.ler_filas(texto) -> list[tuple[str,str]]`, `movidesk.no_horario(agora, horario, dias) -> bool`, `movidesk.acoes_lista(dados) -> list[dict]` (de `ANTIGO/app/ferramentas.py::acoes_lista` + `_html_para_texto`, saída no formato de `historico`: tipo `cliente` quando autor ≠ atendente conhecido e ação pública, `atendente` para pública de quem atende, `interna` para interna).
  - `movidesk.SessaoExpirada(Exception)`.
  - `coleta.processar_movidesk(db, tickets: list[dict], meu_nome: str) -> dict` com `{"novos":[ids], "atualizados":[ids], "cliente_respondeu":[ids], "sairam":[ids], "primeira_leitura": bool}`. Regras (spec 6.5):
    - primeira leitura = nenhum atendimento `movidesk` no banco antes da chamada;
    - ticket já existente (mesmo `chave_externa`, inclusive `removido`) não vira novo; `removido` é ignorado;
    - mudança de fila atualiza `fila/filas`;
    - ticket em `aguardando_cliente` cujo `ultima_acao_data` mudou ou status saiu de “Aguardando cliente” (e não é resolvido/fechado/cancelado) → `etapa='novo'`, `cliente_respondeu=True`;
    - atendimento aberto ausente da leitura → `saiu_da_fila=True`; só vira `concluido` se estava `aguardando_cliente` ou ausente em **2 leituras seguidas** (contador `ausencias` em `progresso`/campo — adicionar `ausencias:int` ao modelo).
  - Nova linha/dificuldade em todo atendimento novo (`triagem`).

- [ ] **Step 1: testes que falham** (fixture `tests/dados/ticket_json.json` com 3 itens no formato `/Ticket/Json`: campos `Number, Id, Subject, TicketDescription, Clients, Category, Urgency, SlaSolutionDate, Status, Owner, LastActionDate`):
  - `test_primeira_leitura`: banco vazio → `primeira_leitura is True`, 3 atendimentos `novo`.
  - `test_nao_duplica`: processar duas vezes → 3 atendimentos.
  - `test_some_e_volta`: leitura com 2 itens, depois 3 → o ausente fica `saiu_da_fila` só após a 1ª ausência, volta normal, mesmo `id` e mesmo `rascunho`.
  - `test_removido_nao_volta`.
  - `test_cliente_respondeu`: atendimento `aguardando_cliente`, nova leitura com `LastActionDate` diferente → `etapa=='novo'` e `cliente_respondeu`.
  - `test_triagem_aplicada`: ticket “Erro ao estornar empenho” → `linha=='contabil'`.
  - `test_redirect_login`: `movidesk.verificar_resposta(status=302, texto="")` levanta `SessaoExpirada` (função `verificar_resposta(status:int, texto:str) -> None`; 301/302/303/307/401/403 → `SessaoExpirada`; ≥400 → `RuntimeError`; corpo HTML com `/Account/Login` → `SessaoExpirada`).
- [ ] **Step 2:** FAIL. **Step 3:** implementar. **Step 4:** PASS.

### Task 5: BootComp — coleta

**Files:** Modify `central/coleta.py`; Test `tests/test_coleta_bootcomp.py`

**Interfaces — Produces:** `coleta.processar_bootcomp(db, dados: dict) -> dict` `{"novos","atualizados","encerrados","acompanhar"}`. `dados` no formato do script antigo (`ANTIGO/app/ponte_chat.py` linhas 280–300 e `sincronizar`): `{eu, abertas:[ids], conversas:[{id, contato, empresa, setor, status, mensagens:[{id,data,de_mim,autor,texto,tipo,anexo}]}], situacao:[{id,status,assigned_agent_id,closed_at}], erro?}`. `titulo = "Chat · " + contato`; `historico` via `_tramites` antigo (tipos `cliente`/`atendente`); mensagem nova do cliente em atendimento `aguardando_cliente` → `etapa='novo'`, `cliente_respondeu=True`; encerra só com certeza (fechado ou de outro dono em `situacao`). `acompanhar` = ids de chats abertos na Central. Com `erro` → não altera nada e guarda o erro no estado da ponte BootComp.

- [ ] **Step 1: testes que falham:** `test_chat_novo`, `test_mensagem_nova_cliente_reabre`, `test_encerra_quando_fechado`, `test_nao_encerra_sem_situacao`, `test_erro_nao_mexe`.
- [ ] **Step 2:** FAIL. **Step 3:** implementar. **Step 4:** PASS.

### Task 6: Ponte com a extensão, ações no Movidesk e regras automáticas

**Files:** Create `central/ponte.py`, `central/acoes_movidesk.py`, `central/regras.py`; Test `tests/test_ponte_acoes.py`

**Interfaces:**
- Produces:
  - `ponte.Ponte` (instância global `ponte.movidesk`): `requisitar(metodo, caminho, dados: list[tuple[str,str]]|None, timeout=60) -> dict{status:int, texto:str}` (bloqueia em `threading.Event`), `entregar() -> list[dict{id, metodo, caminho, dados}]` (marca entregue; reentrega após 30 s sem resposta), `responder(respostas: list[dict{id,status,texto}]) -> int`, `conectada() -> bool` (contato < 90 s), `estado() -> dict{conectada, ultimo_contato, sessao_expirada, erro}`. Timeout → `PonteFalhou`.
  - `ponte.bootcomp_estado` (dict simples atualizado em `/api/coleta/bootcomp`).
  - `acoes_movidesk.Movidesk(base, transporte)`: copiar de `ANTIGO/app/acoes_movidesk.py` (`ler_pagina`, `pagina`, `dados`, `macros`, `id_da_macro`, `aplicar_macro(numero, nome, enviar_saudacao)`, `mudar_status`, `adicionar_acao`) sem o caminho por cookie; `transporte(metodo, caminho, dados) -> str` chama `ponte.requisitar` e `movidesk.verificar_resposta`.
  - `acoes_movidesk.executar(db, acao: AcaoMovidesk, md: Movidesk) -> None`: `macro_iniciar` → `aplicar_macro(..., enviar_saudacao=True)` e depois `mudar_status(atendimento)`; `macro_encaminhar`; `status` com `parametros.status`; `responder` → `adicionar_acao(publica=True)` e status `aguardando`. Sucesso → `estado='feito'`; macro marca `atendimento.macro_aplicada=True` **antes** do status; falha → `estado='erro'`, `atendimento.erro_acao=mensagem`.
  - `regras.ao_assumir(db, atendimento, cfg) -> list[AcaoMovidesk]` (enfileira): só se `cfg.acoes_automaticas`, origem `movidesk`, não `primeira_leitura`, `responsavel_externo` vazio ou == `cfg.meu_nome_movidesk`. Fila do time (primeira fila de `cfg.filas`) e `not macro_aplicada` → `macro_iniciar`; senão, se `status_externo` em (`Na fila`,`Novo`) → `status Em atendimento`.
  - `regras.ao_enviar(db, atendimento, texto) -> AcaoMovidesk` (`responder`; independe de `acoes_automaticas`).
  - `regras.status_desejado(atendimento) -> str|None` e `regras.conferir_espelho(db, cfg) -> list[AcaoMovidesk]`: só para status atual em `Na fila|Em atendimento|Novo` (comparação sem acento/caixa).
- [ ] **Step 1: testes que falham** (transporte falso que grava chamadas e devolve JSON de sucesso):
  - `test_ponte_ida_e_volta`: thread chama `requisitar`; `entregar()` devolve 1 pedido; `responder` libera com `status 200`.
  - `test_ponte_timeout`: `requisitar(timeout=0.1)` sem resposta → `PonteFalhou`.
  - `test_ao_assumir_fila_time_macro`: atendimento na fila 715347 → 1 ação `macro_iniciar`.
  - `test_ao_assumir_fila_pessoal_so_status`.
  - `test_nao_assume_de_outro`: `responsavel_externo="Fulano"` → nenhuma ação.
  - `test_primeira_leitura_sem_acoes`.
  - `test_interruptor_desliga`: `acoes_automaticas=False` → nenhuma ação.
  - `test_macro_nao_repete_apos_falha_status`: transporte falha no `JsonUpdateTicket` → `macro_aplicada True`, `erro_acao` preenchido; novo `ao_assumir` gera só `status`.
  - `test_sessao_expirada_nao_conclui`: transporte devolve 302 → ação `erro`, `ponte.estado()["sessao_expirada"] is True`, atendimento continua na mesma etapa.
- [ ] **Step 2:** FAIL. **Step 3:** implementar. **Step 4:** PASS.

### Task 7: Despacho, pacotes e protocolo do agente

**Files:** Create `central/trabalho.py`, `central/agentes.py`, `agentes/{contabil,tesouraria,planejamento,prestacao}.md`; Modify `central/main.py`; Test `tests/test_trabalho.py`

**Interfaces:**
- Consumes: `casos.buscar_casos`, `casos.rascunho_do_caso`, `central_ajuda.buscar_trechos`, `regras.ao_assumir`, `tempo_real.avisar`.
- Produces:
  - `agentes.perfil(linha) -> dict{linha, nome, instrucoes, habilidades}` (lê `agentes/<linha>.md`: 1ª linha `# Nome`, linha `Habilidades: a, b, c`, resto = instruções; **`instrucoes` termina sempre com o conteúdo de `agentes/_regras.md`**).
  - `agentes.contrato(tipo) -> dict` (JSON Schema do tipo, lido de `agentes/contrato.schema.json`, chave = tipo). Contrato `novo|ajuste`: `diagnostico` (string), `resposta_cliente` (string), `confianca` (`alta|media|baixa`), `fontes` (lista de `{tipo: central_ajuda|caso|licao, ref}`), `perguntas_para_voce` (lista de string), `licao_sugerida` (`{problema, solucao}` ou null); todos obrigatórios, `additionalProperties:false`. `conversa`: `resposta` (string) obrigatório + `resposta_cliente` (string ou null). `licao`: `problema`, `solucao`, `linha`.
  - `agentes.validar(tipo, resultado) -> list[str]` (erros do `jsonschema`; vazio = válido). `agentes.metricas(db) -> dict[linha, {resolvidos, sem_correcao_pct, minutos_ate_rascunho}]`.
  - `trabalho.despachar(db, atendimento, cfg, forcar=False) -> str` (`'base'|'agente'|'ignorado'`): ignora se linha fora de `LINHAS_AUTOMATICAS` e não `forcar`. Caso `alta` → `rascunho_do_caso`, `etapa='revisao'`, `caso_usado_id`, `confianca='alta'`, fontes `[{tipo:'caso',ref:id}]`, evento `rascunho_pronto`. Senão cria `Pacote(tipo='novo')` com `montar_pacote`, `etapa='trabalhando'`. Nos dois casos chama `regras.ao_assumir`.
  - `trabalho.montar_pacote(db, atendimento, tipo, pedido='') -> dict` — exatamente o esboço da spec 7.2 (`pacote_id, tipo, atendimento{origem,numero,linha,titulo,categoria,prazo,historico,anexos:[]}, agente, casos_parecidos, trechos_central_ajuda, pedido_do_usuario, rascunho_anterior, conversa:[{autor,texto}]`, `contrato` = `agentes.contrato(tipo)`).
  - `trabalho.pegar(db) -> dict|None`: pacote `pendente` mais antigo (ou `pego` há > 15 min) → `pego`; `None` se `Ajuste["motor_pausado_ate"]` no futuro. `trabalho.estado_motor(db) -> dict{pausado_ate, pendentes, ultimo_contato}` alimenta `/api/status`.
  - `trabalho.receber_resultado(db, dados) -> None`: valida com `agentes.validar(tipo, dados["resultado"])`; inválido → `HTTP 422` com os erros (o agente local tenta de novo); `tipo novo|ajuste` → `diagnostico, rascunho=resposta_cliente, confianca, fontes, perguntas`, `etapa='revisao'`, `sessao_claude=dados.get('sessao')`, evento `rascunho_pronto`; `conversa` → `Mensagem(autor='agente')` (e, se trouxer `resposta_cliente`, atualiza rascunho e volta a `revisao`); `licao` → `Caso(origem='licao')`. `dados.erro=='limite'` → pacote volta a `pendente`, `motor_pausado_ate = dados.ate or agora+30min`. Outro erro → `etapa='revisao'`, `diagnostico='Não consegui preparar: <erro>'`.
  - Rotas (Bearer): `GET /api/agente/trabalho`, `POST /api/agente/resultado`, `POST /api/agente/andamento {pacote_id, passo}` (acrescenta em `progresso`, evento `andamento`).
- [ ] **Step 1: testes que falham:**
  - `test_despacho_base_alta_sem_pacote`: caso alta existente → `'base'`, nenhum `Pacote`, `etapa=='revisao'`.
  - `test_despacho_agente_cria_pacote_com_trechos`: sem caso → `Pacote` com `trechos_central_ajuda` não vazio e `agente.linha=='contabil'`.
  - `test_prestacao_ignorada_sem_forcar` / `test_forcar_gera`.
  - `test_resultado_vai_para_revisao`.
  - `test_limite_pausa_motor`: resultado `{erro:'limite'}` → pacote `pendente`, `pegar()` devolve `None`; e `despachar` com caso alta continua devolvendo `'base'`.
  - `test_rota_sem_chave_401`.
  - `test_resultado_fora_do_contrato_422`: resultado sem `resposta_cliente` → 422 e atendimento continua `trabalhando`.
  - `test_regras_em_todo_agente`: para as 4 linhas, `perfil(l)["instrucoes"]` termina com o texto de `_regras.md`.
  - `test_pacote_leva_contrato`: `montar_pacote(...)["contrato"] == agentes.contrato("novo")`.
- [ ] **Step 2:** FAIL. **Step 3:** implementar; escrever `agentes/contrato.schema.json`, `agentes/_regras.md` e os 4 `agentes/*.md` (tom cordial e objetivo, português, passos numerados com caminhos de menu Betha, nunca inventar menu/regra: se não souber, listar em `perguntas_para_voce`; sem dados pessoais na `licao_sugerida`). **Step 4:** PASS.

### Task 8: Agente local (Claude Code)

**Files:** Create `agente_local/agente.py`; Test `tests/test_agente_local.py`

**Interfaces:**
- Consumes: rotas da Task 7, `dados/chave.txt`.
- Produces (funções testáveis):
  - `extrair_json(texto) -> dict` (aceita cercas ```json, texto em volta; pega o maior objeto `{...}` balanceado que decodifica).
  - `montar_comando(cfg, sistema_arq, contrato: dict, sessao) -> list[str]`: `[claude, "-p", "--output-format", "json", "--json-schema", json.dumps(contrato), "--strict-mcp-config", "--model", cfg.modelo, "--append-system-prompt-file", sistema_arq, "--allowedTools", "Read,Grep,Glob,WebFetch"] + (["--resume", sessao] if sessao else [])`. O contrato vem no pacote (`pacote["contrato"]`).
  - `rodar(pacote, executar=subprocess.run) -> dict`: grava instruções do agente em `dados/sessoes/<linha>.md`; envia o pacote (JSON) pela entrada padrão; timeout 600 s; lê a saída JSON do CLI (`result`, `session_id`, `is_error`); devolve resultado da spec + `sessao`. Se o JSON do `result` não decodifica → uma nova chamada com `--resume` pedindo “Responda só com o JSON no formato pedido.”; se falhar de novo → `{erro: "...", pacote_id}`. Texto com “usage limit”/“limit reached”/“rate limit” → `{erro:'limite', ate: horário extraído ou None}`.
  - `laco()`: a cada 5 s `GET /api/agente/trabalho`; `POST /api/agente/andamento` com “Analisando o atendimento”; `POST /api/agente/resultado`. Só `urllib` + stdlib.
- [ ] **Step 1: testes que falham:** `test_comando_tem_json_schema` (`"--json-schema"` presente e o valor decodifica para o contrato do pacote), `test_extrair_json_com_cerca`, `test_extrair_json_texto_em_volta`, `test_extrair_json_invalido_levanta`, `test_comando_resume`, `test_rodar_retenta_quando_nao_e_json` (executar falso: 1ª saída texto, 2ª JSON → resultado ok e 2 chamadas), `test_rodar_limite` (saída com “usage limit reached” → `erro=='limite'`).
- [ ] **Step 2:** FAIL. **Step 3:** implementar. **Step 4:** PASS.
- [ ] **Step 5: verificação real:** com a Central rodando, criar atendimento de teste via `POST /api/teste/atendimento` (rota só para desenvolvimento, Task 9) e rodar `.venv\Scripts\python agente_local\agente.py --uma-vez`. Esperado: atendimento em `revisao` com diagnóstico e rascunho em português.

### Task 9: API de atendimentos, base e tempo real

**Files:** Create `central/tempo_real.py`; Modify `central/main.py`; Test `tests/test_api.py`

**Interfaces — Produces** (sem autenticação, só 127.0.0.1):
- `GET /api/atendimentos?origem=&linha=` → lista resumida (id, origem, chave_externa, titulo, linha, etapa, prazo, solicitante, entidade, confianca, cliente_respondeu, saiu_da_fila, erro_acao, progresso[-1]); exclui `removido` e `concluido` com mais de 1 dia.
- `GET /api/atendimentos/{id}` → completo + `mensagens` + `link` (Movidesk `/Ticket/Edit/<n>`; BootComp `https://chatbootv2.bootcomp.com.br`).
- `POST /{id}/enviar {texto}` → Movidesk: `regras.ao_enviar` + `etapa='aguardando_cliente'` + `texto_enviado` + `casos.aprender`; BootComp: idem sem ação (a tela copia). `POST /{id}/salvar {texto}` → `concluido` + aprender. `POST /{id}/ajuste {pedido}` → Pacote `ajuste`, `trabalhando`. `POST /{id}/mensagem {texto}` → Mensagem + Pacote `conversa`. `POST /{id}/gerar` → `despachar(forcar=True)`. `POST /{id}/linha {linha}`. `POST /{id}/concluir`. `POST /{id}/aprender {texto}` → caso `manual`. `DELETE /{id}` → `removido=True`.
- `GET/POST/PUT/DELETE /api/casos` (filtro `linha`, `revisar` = confiança < 0.6), `GET /api/agentes` (perfis + métricas), `GET/PUT /api/config` (intervalo, horário, filas, acoes_automaticas — gravados em `Ajuste`), `POST /api/verificar-agora`, `POST /api/teste/atendimento` (só se `AMBIENTE=desenvolvimento`).
- Extensão (Bearer): `GET /api/extensao/pedidos` (→ `ponte.entregar()` + `{"intervalo_min", "verificar_bootcomp": bool, "acompanhar": [...]}`), `POST /api/extensao/respostas`, `POST /api/coleta/bootcomp`.
- `tempo_real.avisar(evento: str, dados: dict)` → difunde `{"evento","dados"}` em `/ws`; eventos: `atendimentos`, `rascunho_pronto` (`{id, titulo, linha}`), `andamento`, `ponte`.
- [ ] **Step 1: testes que falham:** `test_enviar_movidesk_enfileira_e_aprende`, `test_enviar_bootcomp_sem_acao`, `test_ajuste_cria_pacote`, `test_removido_some_da_lista`, `test_config_persiste`, `test_ws_recebe_evento` (TestClient websocket).
- [ ] **Step 2:** FAIL. **Step 3:** implementar. **Step 4:** PASS.

### Task 10: Monitor (coleta periódica e executor de ações)

**Files:** Create `central/monitor.py`; Modify `central/main.py` (inicia no `lifespan`); Test `tests/test_monitor.py`

**Interfaces — Produces:** `monitor.ciclo_movidesk(db, cfg, md: Movidesk, agora) -> dict`: se fora do horário e não forçado → nada; para cada fila, pagina `/Ticket/Json?Start=..&Limit=50&ViewTicketId=..&QueryEmailsWithErrors=False` até `hasMore` falso (máx. 10 páginas); `processar_movidesk`; para novos/atualizados/cliente_respondeu busca histórico (`md.dados(movidesk_id)` → `acoes_lista`, fallback `md.pagina` para achar o id); se não `primeira_leitura`, `despachar` os novos e os `cliente_respondeu`; `regras.conferir_espelho`. `monitor.executar_acoes(db, md) -> int` (pendentes em ordem). `Monitor` (thread daemon): a cada 10 s executa ações pendentes; a cada `intervalo_min` roda `ciclo_movidesk` se `ponte.movidesk.conectada()`; `verificar_agora()` força.
- [ ] **Step 1: testes que falham:** `test_ciclo_fora_do_horario_nao_le`, `test_ciclo_pagina_e_despacha` (transporte falso com 2 páginas), `test_primeira_leitura_nao_despacha`, `test_sessao_expirada_marca_ponte`.
- [ ] **Step 2:** FAIL. **Step 3:** implementar. **Step 4:** PASS.

### Task 11: Tela da Central

**Files:** Create `static/index.html`, `static/estilo.css`, `static/app.js`; Modify `central/main.py` (serve `/` e `/static`)

**Interfaces — Consumes:** rotas da Task 9, `/ws`.

Visual e estrutura = `docs/maquetes/central-v1.html` (copiar CSS). Telas: **Painel** (colunas por etapa, filtros canal/linha, indicadores: novos, sua revisão, prazo em risco = prazo < 2 h, respondidos hoje, % resolvidos pela base hoje), **Atendimento** (histórico; diagnóstico; rascunho editável; botões Enviar ao cliente / Copiar resposta (BootComp) / Salvar sem enviar / Pedir ajuste / Guardar como aprendizado / Gerar rascunho / Concluir / Remover; fontes; conversa com o agente; troca de linha; aviso vermelho de `erro_acao`; perguntas do agente), **Agentes** (somente leitura: perfis e métricas), **Base de conhecimento** (lista, filtros, editar, desativar, apagar, escrever caso), **Configurações** (filas, horário, intervalo, ações automáticas, chave para a extensão, estado das conexões e do motor). Barra lateral com conexões (Movidesk, BootComp, Claude) e botão “Verificar agora”. Recarrega por evento do `/ws`; `rascunho_pronto` → `new Notification("#<n> · <Linha>: rascunho pronto para revisar")` (pede permissão no primeiro acesso) e, ao clicar, abre o atendimento. A página também chama `chrome.runtime.sendMessage(EXT_ID, {tipo:"acordar"})` depois de Enviar (ID da extensão salvo em Configurações; ignorar se ausente).

- [ ] **Step 1:** implementar.
- [ ] **Step 2: verificação no navegador:** subir a Central, criar 3 atendimentos de teste (`/api/teste/atendimento`), abrir `http://127.0.0.1:8000` no painel do navegador: cartões nas colunas certas, abrir atendimento, editar e “Salvar sem enviar” → vai para Concluídos e aparece em Base de conhecimento; nenhum erro no console.

### Task 12: Extensão do Chrome

**Files:** Create `extensao/manifest.json`, `extensao/background.js`, `extensao/bootcomp.js`, `extensao/popup.html`, `extensao/popup.js`

Decisões:
- MV3; `permissions: ["alarms","storage","scripting","tabs"]`; `host_permissions: ["https://atendimentocloud.movidesk.com/*","https://chatbootv2.bootcomp.com.br/*","https://*.supabase.co/*","http://127.0.0.1:8000/*"]`; `externally_connectable.matches: ["http://127.0.0.1:8000/*"]`; content script `bootcomp.js` em `https://chatbootv2.bootcomp.com.br/*`.
- Popup: campo “Chave da Central” (salva em `chrome.storage.local`), estado (Central, Movidesk, BootComp) e botão “Testar”.
- `background.js`: alarme `pulso` a cada 0,5 min → `GET /api/extensao/pedidos`; havendo pedidos, entra em modo rápido (consulta a cada 1 s por 2 min). Mensagem externa `acordar` → modo rápido. Cada pedido Movidesk: `fetch(base+caminho, {method, credentials:"include", headers: {"X-Requested-With":"XMLHttpRequest","Accept":"application/json, text/javascript, */*; q=0.01","Content-Type":"application/x-www-form-urlencoded; charset=UTF-8"}, body: URLSearchParams(dados), redirect:"manual"})`; `opaqueredirect`/redirecionado para login → `status 401`. Se a resposta vier 401 e houver aba do Movidesk aberta, repetir dentro da aba (`chrome.scripting.executeScript({world:"MAIN"})` com o mesmo fetch) antes de devolver. Envia `POST /api/extensao/respostas`.
- `bootcomp.js`: porta a lógica de leitura do script v1.4 (`ANTIGO/app/ponte_chat.py::script`, achar URL/chave do Supabase, sessão no `localStorage`, `conversations`/`messages`/`contacts`/`departments`, `situacao` dos ids em `acompanhar`), roda a cada `intervalo_min` (recebe do background) e faz `POST /api/coleta/bootcomp` via mensagem ao background (que tem a chave). Liderança entre várias abas igual ao antigo.
- [ ] **Step 1:** implementar.
- [ ] **Step 2: verificação real (com o Leonardo):** carregar sem compactação em `chrome://extensions`, colar a chave, Movidesk logado: em até 1 min a barra lateral mostra “Movidesk · lido há …” e os tickets das duas filas aparecem (primeira leitura sem macros). Com a aba do BootComp aberta, os chats atribuídos aparecem. Confirmar se o fetch pelo background leva a sessão; se não, confirmar que o caminho pela aba funciona.

### Task 13: Instalação, LEIA-ME e verificação ponta a ponta

**Files:** Create `LEIA-ME.md`; Modify `iniciar.cmd`

- [ ] **Step 1:** `LEIA-ME.md` curto: instalar, iniciar, carregar a extensão, colar a chave, onde ficam os dados, como desligar as ações automáticas.
- [ ] **Step 2:** `.venv\Scripts\python -m pytest -q` → tudo verde.
- [ ] **Step 3: ponta a ponta com o Leonardo, ações automáticas desligadas primeiro:** ticket real novo de Contábil → aparece → rascunho (base ou agente) → notificação do Windows → editar → “Enviar ao cliente” num ticket de teste (o antigo usou o 71210) → resposta no Movidesk e status “Aguardando cliente” → caso na Base. Depois religar as ações automáticas.

---

## Fica para depois (spec 12b, item 6)

Anexos (download pela extensão), gatilho pela notificação do Movidesk, lição resumida pelo agente (`tipo: licao` já existe no protocolo), tela de Agentes editável, métricas detalhadas.
