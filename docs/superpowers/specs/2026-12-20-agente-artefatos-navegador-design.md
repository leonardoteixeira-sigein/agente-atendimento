# Agente de artefatos pela Central, com navegador próprio — desenho curto

Data: 2026-12-20 · Aprovado pelo Leonardo ("faça a opção 2").

## Por quê
Tickets como o 70815 pedem relatório ou script. Hoje o técnico copia o pedido, abre o Claude na pasta
`artefatos-betha` e conversa lá. O objetivo é fazer isso **por dentro da Central**: o agente da linha monta o pedido,
o técnico confere, envia, conversa com o agente de artefatos no próprio atendimento e recebe o branch/PR de volta.

## O que ficou provado
- `claude -p --chrome` existe, mas a extensão Claude in Chrome se liga ao app Claude Desktop e o Claude Code em
  segundo plano vê 0 navegadores (testado com a mesma conta e com o Chrome reiniciado). Sem documentação oficial para
  escolher o programa. Descartado como base.

## Abordagens consideradas
1. Reconectar a extensão ao Claude Code (`/chrome`): não documentado, disputa com o app Desktop. Descartada.
2. **Navegador próprio da Central (escolhida)**: um Chrome com perfil separado, controlado pelo Playwright, oferecido
   ao agente de artefatos como ferramentas MCP. Independente do app e da extensão.
3. Link `claude://code/new` ou plano B (copiar e colar): a conversa fica fora da Central. Recusada pelo Leonardo.
4. Tarefa agendada do app Desktop: atraso de até 15 min e cota gasta em cada verificação. Descartada.

## Como funciona
- **Navegador da Central** (`navegador/servidor.py`, servidor MCP em Python, `mcp` + `playwright`):
  - usa o **Chrome já instalado**, com perfil próprio em `dados/navegador-studio/` e depuração só em `127.0.0.1:9333`;
    se o Chrome da Central não estiver aberto, o servidor abre; a janela fica visível e persiste entre demandas;
  - o técnico entra no Studio (Betha) nessa janela uma vez; o login fica no perfil;
  - ferramentas com os mesmos nomes e o mesmo sentido do Claude in Chrome que as skills do `artefatos-betha` usam:
    `tabs_context_mcp`, `navigate`, `get_page_text`, `javascript_tool`, `find`, `read_page`, `computer`
    (clique por ref ou coordenada, digitar, tecla, rolar, esperar, captura de tela), `browser_batch`, `file_upload`;
  - cada demanda trabalha na própria aba; downloads vão para a pasta Downloads do usuário (o `baixar_jrxml` usa isso).
- **Pedido de artefato**: o contrato `novo` ganha `pedido_artefato` (ou null): sistema, entidade, tipo
  (relatorio | script_leitura | script_grava), título, requisitos, dúvidas. Sem dados pessoais (regra 6).
- **Atendimento** ganha `artefato` (JSON): pedido, estado (sugerido → na_fila → trabalhando → pergunta → concluido |
  erro), sessão do Claude, branch, link do PR ou de comparação, artefatos criados, resumo da conferência.
- **Fila própria**: pacotes `artefato` não travam os rascunhos. O agente local roda um segundo laço só para eles
  (`pegar(tipos=...)`), um por vez, com tempo máximo de 60 min.
- **Agente local** roda o Claude Code com `cwd = C:\GitHub\sigeinbr\artefatos-betha` (CLAUDE.md e skills dele valem),
  `--mcp-config` com o navegador da Central, `--allowedTools` restrito (navegador, Read/Write/Edit/Glob/Grep, git, gh,
  `python ferramentas/*`), `--permission-mode acceptEdits`, `--json-schema` com o contrato `artefato`
  (`situacao`: pergunta | concluido | erro, `mensagem`, `perguntas`, `branch`, `pr_url`, `artefatos`, `conferencia`)
  e `--append-system-prompt-file agentes/artefatos_central.md`: está sendo chamado pela Central sem interação; quando
  precisar do técnico, para e devolve `situacao: pergunta`; usa as ferramentas do navegador da Central no lugar do
  Claude in Chrome. A resposta do técnico volta na mesma sessão (`--resume`).
- **Tela**: a conversa vira a coluna da direita, da altura da tela, com o campo sempre visível e um seletor
  "Agente da linha / Agente de artefatos". Dados e Fontes sobem recolhidos para o topo da coluna do histórico. O
  pedido de artefato aparece no centro com "Enviar ao agente de artefatos"; o andamento, as perguntas e o PR aparecem
  na conversa e num cartão no centro.

## Regras
- Nada vai ao agente de artefatos sem o clique do técnico. As regras de segurança do `artefatos-betha` (entidade
  Custom, `[AGENTE]`, nunca flexibilizar, nunca executar script que grava no cliente) continuam valendo: vêm do
  CLAUDE.md dele, que o Claude lê por rodar naquela pasta.
- O repositório `artefatos-betha` (compartilhado) **não é alterado** pela Central: a adaptação ao navegador da Central
  vai no texto acrescentado pela Central.
- O navegador da Central só escuta em 127.0.0.1. Ele guarda só o login do Studio.

## Fica para depois
- Perguntas do agente no meio da construção sem parar a rodada (hoje ele para, pergunta e retoma).
- Vários navegadores para vários técnicos.

## Decisões do construtor
- Chrome instalado (canal `chrome`) em vez de baixar o Chromium: menos download, mesmo navegador do Studio.
- O servidor MCP conecta por CDP a um Chrome de longa duração, para várias rodadas usarem o mesmo login.
