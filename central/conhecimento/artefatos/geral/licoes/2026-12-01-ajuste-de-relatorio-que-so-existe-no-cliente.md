---
data: '2026-12-01'
sistema: _geral
status: validada
origem: 2026-12-01-pirai-vales-transporte-quebras
tags: [studio, ajuste, entidade-cliente, jrxml, seguranca]
---

# Ajuste de relatório que só existe na base do cliente

**Situação:** o pedido era ajustar um relatório "... - <sigla do cliente>" que **não existe na Custom**. Ele foi copiado e alterado direto na entidade do cliente por outro técnico. O agente não pode criar nem editar nada lá.

**Como foi feito (com autorização do técnico para abrir a base do cliente só para leitura):**
1. Troque a entidade pelo seletor do topo e anote o id (ex.: PIRAI = `database:6812,entity:7183`). Lá use **só** a lista, o detalhe e o **VISUALIZAR** da fonte. EDITAR, COPIAR e EXECUTAR ficam proibidos.
2. Leia a fonte por VISUALIZAR, com a técnica base64 + `<article>`, e grave em `demandas/<pasta>/fonte-original-<sigla>.groovy`.
3. O .jrxml do cliente **não** sai: o download exige abrir o editor, e isso cria rascunho na base do cliente. A leitura pela API (`$http` na página) dentro da entidade do cliente foi **bloqueada pelo modo automático** ("Unauthorized Access"). Não insista.
4. Volte para a Custom e procure o artefato-irmão de onde o do cliente foi copiado (mesmo título com outro sufixo, ex.: "- RJ"). COPIAR o irmão traz a fonte, os parâmetros e o .jrxml já ligados.
5. Na cópia `[AGENTE]` do relatório: PROPRIEDADES → "Script de fonte dinâmica" → escolha a fonte `[AGENTE]` (busca no select2 por JS). O mapeamento de FONTE DINÂMICA continua valendo quando os nomes dos parâmetros são iguais.

**Entrega:** o técnico aplica no artefato do cliente a fonte e o .jrxml novos e confere o que o .jrxml do cliente tinha a mais (no caso, uma coluna de organograma).

**Visto também em: 2026-12-03-frontin-extrato-parcela-complementar.** Caminho mais simples: o técnico copiou o "[<sigla>] ..." do cliente para a Custom, com a fonte junto. O agente copiou fonte e relatório como `[AGENTE]` (COPIAR, sem EDITAR no original), trocou o script em PROPRIEDADES e baixou o .jrxml da cópia `[AGENTE]`. Nesse caso, a fonte do cliente tinha `Notificacao.nova(...).enviar()` na validação do parâmetro obrigatório, e o `classificar.py` marcava `grava`. A cópia `[AGENTE]` deixou só o `suspender`.
