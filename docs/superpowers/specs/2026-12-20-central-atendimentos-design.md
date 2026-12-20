# Central de Atendimentos — desenho do piloto

Data: 2026-12-20 · Status: aguardando aprovação (revisado com as respostas do Leonardo) · Maquete visual: `docs/maquetes/central-v1.html`

## 1. Intenção e porquê

Leonardo é especialista nos sistemas Betha de **Contabilidade e Tesouraria** e trabalha numa empresa de atendimento.
Hoje os pedidos chegam por dois canais separados: **tickets do Movidesk** e **chats do BootComp**. Ele quer um lugar
único para gerenciar tudo, com o Claude como inteligência por trás: agentes especializados por linha de atendimento
preparam diagnóstico e resposta, ele revisa e envia, e **tudo o que ele envia ou corrige vira aprendizado** para os
próximos casos.

Já existe um protótipo (“Taberna”, em `C:\GitHub\sigeinbr\Projeto antigo`) que provou as integrações, mas tem visual
de jogo de cartas (personagens, XP, grimório), inadequado para a empresa. Esta é a versão séria, começando por um
**piloto na máquina do Leonardo, hoje**.

Sucesso do piloto: ao longo de um dia de trabalho, os tickets e chats novos aparecem sozinhos no painel, chegam com um
rascunho pronto da linha certa, Leonardo responde tudo pela Central, e a base de casos resolvidos cresce com o que ele
enviou.

## 2. Objetivos, não-objetivos e anti-objetivos

**Objetivos do piloto**
- Painel único com tickets do Movidesk (filas configuradas) e chats do BootComp atribuídos a ele.
- Coleta **automática**, sem ele pedir: novos itens aparecem em até ~2 min (ou na hora, se o gatilho da notificação funcionar).
- Agentes por linha: **Contábil, Tesouraria, Planejamento, Prestação de contas**.
- Base de casos resolvidos consultada **antes** do Claude; o Claude só é chamado quando não há caso parecido o bastante.
- Motor = **Claude Code com o plano do usuário** (`claude -p`), nunca a API paga.
- Responder pela Central: no Movidesk, a Central envia (resposta + status); no BootComp, a Central deixa a resposta pronta para copiar.
- Aprendizado: cada resposta enviada vira caso resolvido; correções do Leonardo sobre o rascunho pesam mais.
- Notificação do Windows da própria Central quando um rascunho fica pronto.

**Não-objetivos (ficam para depois)**
- Vários usuários, várias empresas, permissões, servidor da empresa.
- Envio de mensagem pelo BootComp (precisa investigar como a tela grava).
- Mapa do conhecimento em grafo, pacote de exportação, avisos por celular/Discord, painel de custos.
- API do Claude paga (fora de cogitação por falta de autorização de gasto).

**Anti-objetivos (seria fracasso mesmo funcionando)**
- **Resposta ao cliente** sem o clique do Leonardo. (Macro de atribuir com saudação e troca de status são
  automáticas, como no antigo — decisão do Leonardo; ver seção 9.)
- Cancelar, resolver ou fechar tickets pela Central.
- Visual de jogo (personagens, XP, níveis, “missões”, “taberna”) em qualquer tela ou texto.
- Dados pessoais de clientes (CPF, CNPJ, e-mail, telefone, nomes) guardados na base de conhecimento.
- Disparar macros/saudações em massa (por exemplo, na primeira leitura de uma fila cheia).

## 3. Restrições

- **Sem API do Movidesk e do BootComp** para o usuário: o acesso é pela sessão dele, no navegador.
- **Sem gasto com API**: o Claude entra só via Claude Code com o plano do usuário. O plano tem cota por janela de horas;
  por isso a base vem primeiro e as chamadas devem ser enxutas.
- **Máquina Windows** do Leonardo; Chrome é o navegador em uso; Python disponível.
- Pasta do projeto novo: `C:\GitHub\sigeinbr\agente-atendimento\Central` (não é repositório git ainda).
- O projeto antigo é **referência e fonte de código** para copiar e adaptar, não dependência.

## 4. Abordagens consideradas

**Coleta no Movidesk/BootComp**
- **Escolhida — extensão própria do Chrome (Manifest V3).** Faz os GETs com a sessão viva do usuário e executa as ações
  aprovadas. Mais estável que o Tampermonkey, não depende de terceiro, dá para distribuir depois.
- Tampermonkey (como no antigo): mais rápido de reaproveitar, mas frágil e exige instalar dois programas.
- Navegador automático no servidor / cookie copiado para o Python: sessão expira (cookie do Movidesk cai ao sair;
  token do BootComp vence a cada hora). Descartado.
- Ler a central de notificações do Windows: permissão especial, só traz título/texto. Descartado como fonte;
  a notificação será aproveitada **dentro da página** (seção 6.2) apenas como acelerador.

**Motor**
- **Escolhida — Claude Code (`claude -p`) com o plano do usuário**, por um “agente local” que troca JSON com a Central.
  Cada usuário futuro roda o seu com o próprio plano.
- API do Claude no servidor: descartada (sem autorização de gasto).

**Base do código**
- **Escolhida — projeto novo** com tela e nomes novos, copiando do antigo só os módulos que valem (seção 8).
- Renomear o antigo: carregaria todo o vocabulário e o acoplamento de jogo. Descartado.

## 5. Visão geral

```
 Chrome (logado)               Central (FastAPI, localhost:8000)          Agente local
 ┌─────────────────────┐ JSON  ┌────────────────────────────────┐  JSON   ┌──────────────────────┐
 │ Extensão Central    │ ────► │ /api/coleta  (itens brutos)    │ ──────► │ pergunta por trabalho│
 │ · GET filas Movidesk│       │ normaliza → Atendimento        │         │ roda claude -p como  │
 │ · GET chats BootComp│       │ triagem (linha) + base de casos│ ◄────── │ agente da linha      │
 │ · escuta notificação│ ◄──── │ fila de ações aprovadas        │  JSON   │ devolve diagnóstico, │
 │ · executa ações     │ ação  │ painel / atendimento / base    │         │ resposta, lição      │
 └─────────────────────┘       └────────────────────────────────┘         └──────────────────────┘
```

Três peças, todas na máquina do Leonardo no piloto:
1. **Central** — servidor Python (FastAPI + SQLite) com a tela.
2. **Extensão Central** — extensão do Chrome carregada em modo desenvolvedor.
3. **Agente local** — programa que roda o Claude Code. No piloto pode ser iniciado junto com a Central, mas conversa com
   ela **só pelo protocolo JSON** (seção 7), para que depois cada colega rode o seu.

## 6. Coleta automática

### 6.1 Movidesk
- A extensão faz GET em `/Ticket/Json?Start=..&Limit=..&ViewTicketId=<visão>&QueryEmailsWithErrors=False`
  (o mesmo que a tela usa; paginação por `hasMore`), para cada fila configurada. Filas iniciais (do antigo):
  `715347: Contábil - Fila de atendimento` e `1037853: Leonardo Fonseca`.
- Para abrir o atendimento: página `/Ticket/Edit/<número>` + `/Ticket/JsonGetData` para histórico de ações (ver
  `acoes_movidesk.py` e `ler_tramites` do antigo).
- Leitura com `credentials: include` a partir da extensão (permissão de host), sem precisar de aba aberta enquanto
  houver sessão logada. Se o Movidesk redirecionar para login (301/302/401/403), a extensão reporta “sessão
  expirada” e a Central mostra o alerta vermelho.
- A extensão envia os itens **brutos** para a Central (`POST /api/coleta`); quem normaliza é a Central
  (reaproveita `movidesk.normalizar`).

### 6.2 Gatilho pela notificação do Movidesk (acelerador)
- Na aba do Movidesk, a extensão injeta um script que envolve `window.Notification` (e
  `ServiceWorkerRegistration.prototype.showNotification`, se usado pela página) para detectar quando o Movidesk vai
  notificar; nesse momento dispara uma coleta imediata. Não bloqueia a notificação original.
- **Precisa ser verificado na tela real** durante a construção. Se o Movidesk notificar por push do service worker
  (fora do alcance da página), o acelerador fica desligado e vale só o intervalo.

### 6.3 BootComp
- Na aba do BootComp (`chatbootv2.bootcomp.com.br`), a extensão lê a sessão do Supabase no `localStorage`
  (token, id do usuário) e a chave pública nos arquivos da página, como o script v1.4 do antigo (`ponte_chat.py`).
- GETs no REST do Supabase: `conversations` atribuídas ao usuário e não fechadas, `messages` de cada uma,
  `contacts`, `departments`. Exige a aba do BootComp aberta.
- Chat encerrado no BootComp → atendimento concluído na Central.

### 6.4 Frequência
- Intervalo padrão **2 min** para as duas fontes, só no horário configurado (padrão: seg–sex, 08:30–12:00 e
  13:00–17:30, Brasília). Configurável na tela.
- Um botão “Verificar agora” no topo.
- Status de cada conexão na barra lateral (“lido há 2 min”, vermelho quando a sessão cai).

### 6.5 Regras herdadas do antigo (mantidas)
- Ticket que muda de fila não vira atendimento novo; que sai das filas fica marcado “saiu da fila”.
- Atendimento removido da Central não volta.
- **Primeira leitura** (Central sem nenhum ticket): só cria os atendimentos; nenhuma macro, status ou saudação.
- Quando o cliente responde (ação nova ou status sai de “Aguardando cliente”), o atendimento volta para a fila
  com a marca “cliente respondeu”, e o próximo rascunho leva a conversa anterior.

## 7. Motor: agente local e protocolo JSON

### 7.1 Fluxo de um atendimento
1. Atendimento novo → **triagem** sem IA: linha (Contábil/Tesouraria/Planejamento/Prestação) por palavras-chave,
   categoria e fila; dificuldade 1–5 (reaproveita `mecanico.py` / `avaliacao.py`).
   **Rascunho automático só para Contábil, Tesouraria e Planejamento** (decisão do Leonardo). Prestação de contas e
   tickets sem linha reconhecida ficam em “Novos” sem rascunho; ele pode trocar a linha ou clicar “Gerar rascunho”.
2. **Base primeiro** (reaproveita `motor.py`/`decisoes.py`, BM25 + sinônimos):
   - confiança alta → a Central monta o rascunho sozinha a partir do caso (sem Claude);
   - média → o pacote vai ao agente com o caso sugerido, para conferir/adaptar;
   - nada parecido → o pacote vai ao agente normalmente.
3. O agente local pega o pacote, roda o Claude Code e devolve o resultado.
4. Rascunho pronto → coluna “Sua revisão” + notificação do Windows (“#71342 · Contábil: rascunho pronto”).

### 7.2 Protocolo (HTTP local, JSON)
- `GET /api/agente/trabalho?agente_id=..` → próximo **pacote de atendimento** ou vazio (o agente consulta a cada ~5 s).
- `POST /api/agente/resultado` → resultado.
- `POST /api/agente/andamento` → passos (“consultando a central de ajuda…”) para a barra de progresso.
- Autenticação: chave local gerada na instalação (cabeçalho `Authorization: Bearer ...`).

Pacote (esboço):
```json
{
  "pacote_id": "a1b2", "tipo": "novo|ajuste|conversa",
  "atendimento": {"origem": "movidesk|bootcomp", "numero": "71342", "linha": "contabil",
    "titulo": "...", "categoria": "...", "prazo": "...",
    "historico": [{"autor": "cliente|atendente|sistema", "data": "...", "texto": "..."}],
    "anexos": [{"nome": "bloqueio.png", "url": "/api/anexos/12"}]},
  "agente": {"linha": "contabil", "instrucoes": "...", "habilidades": ["..."]},
  "casos_parecidos": [{"id": 31, "problema": "...", "solucao": "...", "confianca": "alta"}],
  "trechos_central_ajuda": [{"titulo": "...", "texto": "...", "origem": "..."}],
  "pedido_do_usuario": "texto, quando for ajuste ou conversa",
  "rascunho_anterior": "quando for ajuste"
}
```
Resultado (esboço, validado pela Central):
```json
{
  "pacote_id": "a1b2",
  "diagnostico": "...", "resposta_cliente": "...",
  "confianca": "alta|media|baixa",
  "fontes": [{"tipo": "central_ajuda|caso|licao", "ref": "..."}],
  "perguntas_para_voce": ["só se faltar algo que só o atendente sabe"],
  "licao_sugerida": {"problema": "...", "solucao": "..."}
}
```

### 7.3 Como o agente roda o Claude Code
- `claude -p --output-format json` com o prompt de sistema do agente da linha (`--append-system-prompt-file`),
  o pacote na entrada padrão e pedido explícito de resposta no formato do resultado. Se a saída não for JSON válido,
  uma nova tentativa curta pedindo só o JSON; se falhar de novo, o atendimento vai para revisão com o erro.
- Uma sessão do Claude Code por atendimento (`--resume`), para que ajustes e conversas continuem o raciocínio.
- Ferramentas permitidas no piloto: só leitura (`Read`, `Grep`, `Glob`, `WebFetch` restrito às centrais de ajuda Betha).
  Nada de Chrome/escrita. A base da central de ajuda e os casos já vão no pacote.
- Um atendimento por vez por padrão (configurável), com tempo máximo por execução (~10 min).
- Se o Claude Code acusar limite do plano, o agente pausa, a Central mostra “motor pausado até HH:MM” e os
  atendimentos ficam na fila; a base continua respondendo os casos de confiança alta.

### 7.3a Regra obrigatória: todo agente responde em JSON (pedido do Leonardo)

Vale para todos os agentes da Central, atuais e futuros, em três camadas:
1. **Contrato único** em `agentes/contrato.schema.json` (JSON Schema do resultado da seção 7.2, um por tipo de pacote:
   `novo|ajuste|conversa|licao`). É a fonte única do formato.
2. **O Claude Code é obrigado a seguir o contrato**: toda chamada usa `claude -p --output-format json --json-schema
   <contrato do tipo>`. Verificado em 2026-12-20 com o Claude Code 2.1.340 na máquina do Leonardo: a resposta veio
   validada no campo `result`.
3. **Regra escrita em todo agente**: `agentes/_regras.md` (formato JSON, sem texto fora do JSON, nunca inventar menu,
   perguntas quando faltar informação, sem dados pessoais) é acrescentado automaticamente às instruções de cada
   agente; um agente novo não precisa repetir.
4. **A Central confere de novo** ao receber (`jsonschema`): resultado fora do contrato é recusado, o agente local tenta
   uma vez mais e, se falhar, o atendimento vai para revisão com o erro. Nada fora do contrato vira rascunho.

Outras escolhas do teste: o agente roda com `--strict-mcp-config` (sem os conectores pessoais do usuário, como o
Google Drive que o teste tentou usar) e com modelo configurável, padrão `sonnet`, para gastar menos da cota do plano.

### 7.4 Agentes por linha
- Quatro perfis fixos no piloto (Contábil, Tesouraria, Planejamento, Prestação de contas), cada um com: instruções
  (tom, como diagnosticar, o que nunca inventar), habilidades (assuntos) e fontes da central de ajuda da linha
  (`app/conhecimento/<linha>` do antigo). Editáveis na tela de Agentes.
- Métricas reais na tela (casos resolvidos, aprovados sem correção, tempo até o rascunho). Sem XP, nível ou retrato.

## 8. O que copiar do projeto antigo

| Antigo | Uso no novo |
|---|---|
| `app/movidesk.py` | normalização dos tickets, filas, horário |
| `app/acoes_movidesk.py` | montagem das ações (macro, status, resposta) — transporte passa a ser a extensão |
| `app/ponte_chat.py` (script) | lógica de leitura do BootComp/Supabase, portada para a extensão |
| `app/regras_movidesk.py`, `app/monitor.py` | regras de espelhar status, primeira leitura, cliente respondeu |
| `app/motor.py`, `app/decisoes.py`, `app/mecanico.py` | base primeiro, triagem e confiança |
| `app/lgpd.py` | limpeza de dados pessoais antes de virar conhecimento |
| `app/anexos.py` | extração de texto de anexos |
| `app/conhecimento/` | base da central de ajuda e artefatos por linha |
| `app/taberna_claude.ps1`, `app/ponte_claude.py` | referência de como chamar o `claude -p` no Windows |
| testes correspondentes em `tests/` | ponto de partida dos testes |

Tudo renomeado para o vocabulário novo: atendimento (não missão/casa), agente (não personagem), caso resolvido /
lição (não grimório), base de conhecimento.

## 9. Ações no Movidesk e BootComp

- **Enviar ao cliente (Movidesk):** a Central põe uma ação na fila; a extensão a executa (`/Ticket/JsonSaveAction`,
  ação pública) e muda o status para “Aguardando cliente”; o resultado volta para a Central.
- **Automático, como no antigo (decisão do Leonardo):** quando o agente local **pega** um ticket das linhas com
  rascunho automático, a Central pede à extensão:
  - fila do time: macro “ATRIBUIR PRA MIM E INICIAR ATENDIMENTO” + saudação, depois status “Em atendimento”;
  - fila pessoal: só o status “Em atendimento”.
  Atendimento sem agente (ex.: Prestação, sem linha, ou recolhido) = “Na fila”; na fila do time, a macro
  “ATRIBUIR PRA MIM E ENCAMINHAR PARA A FILA” quando ele assumir sem agente.
- Proteções herdadas: **primeira leitura** nunca aplica macro/status; a verificação periódica só corrige status em
  “Na fila”, “Em atendimento” ou “Novo” e respeita status postos à mão; nunca assume sozinha ticket que já é de
  outro atendente; uma macro por ticket (depois, só status).
- Interruptor em Configurações para desligar as ações automáticas (volta a exigir o clique), útil no primeiro dia.
- **BootComp:** botão “Copiar resposta” e link para abrir o chat. Concluir na Central não muda nada no BootComp.
- Ação que falha: aviso vermelho no atendimento, com o motivo, e nova tentativa manual.

## 10. Aprendizado

- **Ao enviar** (ou “salvar sem enviar”): a Central compara o rascunho do agente com o texto enviado.
  - Sem mudança relevante → o caso usado (se houve) sobe de confiança; se não havia caso, cria um caso novo.
  - Com mudança → caso novo (ou atualizado) com a versão enviada; a confiança do caso sugerido cai.
- **Lição pelo agente:** depois do envio, um pacote `tipo: "licao"` vai ao agente para resumir problema → solução
  em linguagem reutilizável. Sem motor disponível, vale a versão mecânica do antigo.
- Tudo passa por `lgpd.anonimizar` antes de gravar.
- “Guardar como aprendizado” grava na hora o que estiver no rascunho ou na conversa.
- Tela **Base de conhecimento**: lista com problema, solução, linha, origem, confiança e uso; revisar, editar,
  desativar, apagar e escrever casos à mão.

## 11. Telas (conforme a maquete aprovada)

- **Painel:** colunas Novos → Agente trabalhando → Sua revisão → Aguardando cliente → Concluídos hoje; filtros por
  canal e linha; indicadores do dia; atualização em tempo real (WebSocket).
- **Atendimento:** histórico à esquerda; diagnóstico + rascunho editável + botões (Enviar ao cliente, Salvar sem enviar,
  Pedir ajuste ao agente, Guardar como aprendizado) no centro; dados, fontes e conversa com o agente à direita.
- **Agentes**, **Base de conhecimento**, **Configurações** (filas, horário, intervalo, conexões, chave do agente local).
- Visual sóbrio da maquete: barra lateral azul-escura, cores por linha, sem elementos de jogo.

## 12. Instalação e uso no piloto

- Python + `pip install`, `iniciar.cmd` sobe a Central e o agente local; abre `http://localhost:8000`.
- Extensão: Chrome → `chrome://extensions` → modo desenvolvedor → “Carregar sem compactação” → pasta `extensao/`.
- Claude Code já instalado e logado no plano do usuário.
- Sem senha de login no piloto (só `localhost`); a Central aceita conexões apenas de `127.0.0.1`.

## 12a. Decisões tomadas na revisão (chamadas do Claude, corrigíveis)

- **Anexos:** no piloto, a extensão baixa os anexos de imagem/PDF/texto do ticket (até 5 MB cada) com a sessão do
  usuário e envia à Central (`POST /api/coleta/anexo`); o pacote leva o caminho local. Se o download falhar, o agente
  recebe só o nome do anexo e diz que não conseguiu ver.
- **Concluído:** “Aguardando cliente” = resposta enviada pela Central. “Concluídos hoje” = ticket que saiu das filas
  como resolvido/fechado no Movidesk, chat encerrado no BootComp, ou atendimento marcado “Concluir” pelo Leonardo.
- **Linhas:** os quatro perfis de agente existem (são só instruções + fontes). Ticket sem linha reconhecida fica
  “Sem linha” (sem rascunho automático). Filas novas podem ser acrescentadas em Configurações.
- O tipo de pacote inclui `licao` além de `novo|ajuste|conversa`.

## 12b. Ordem de construção (decisão do Leonardo: o que der hoje, o resto ao longo da semana)

Cada etapa termina utilizável:
1. Central básica: banco, normalização Movidesk/BootComp, painel e tela de atendimento no visual da maquete.
2. Extensão: coleta automática do Movidesk (intervalo de 2 min) e do BootComp.
3. Agente local com Claude Code + protocolo JSON + base primeiro + notificação do Windows.
4. Ações no Movidesk (macro, status, enviar resposta) e “Copiar resposta” do BootComp.
5. Aprendizado (casos a partir do enviado) e tela Base de conhecimento.
6. Depois: anexos, gatilho pela notificação, lição resumida pelo agente, tela de Agentes editável, métricas.

Ambiente verificado na máquina: Python 3.11.2 (pelo `py`; o `python` do PATH é o atalho da Microsoft Store),
Claude Code em `%USERPROFILE%\.local\bin\claude.exe`, sem Node.

## 13. Decisões do construtor (deixadas em aberto)

- Estrutura de pastas e nomes dos módulos, desde que o vocabulário seja o novo.
- Tela em HTML/CSS/JS sem etapa de compilação (sem Node), podendo dividir em vários arquivos.
- Formato exato das tabelas SQLite e dos JSONs, respeitando os campos dos esboços.
- Como o agente local é implementado (Python ou PowerShell), desde que fale só pelo protocolo.
- Limiares de confiança da base (partir dos valores do antigo).
- Testes: copiar e adaptar os do antigo para o que for reaproveitado; testes novos para protocolo e normalização.
