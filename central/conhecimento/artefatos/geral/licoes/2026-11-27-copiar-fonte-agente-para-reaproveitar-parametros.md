---
data: '2026-11-27'
sistema: _geral
status: validada
origem: 2026-11-27-porto-real-balancete-por-almoxarifado
tags: [studio, parametro, copiar, fonte-dinamica]
---

# Copiar uma fonte `[AGENTE]` para reaproveitar os parâmetros

**Descoberta:** COPIAR (menu da engrenagem ao lado de VISUALIZAR, no detalhe do script) copia o código **e os parâmetros** do script, inclusive listas dinâmicas e o filtro avançado. Numa fonte nova com os mesmos parâmetros (período, entidade, almoxarifado), isso evita refazer o diálogo de parâmetros.

**Como:** copie só scripts `[AGENTE]` e dê à cópia o nome `[AGENTE] Fonte - <título>` (sem cliente nem município). Depois, EDITAR → troque o código → em "Editar parâmetros" ajuste o que muda (ex.: Lista simples → Lista múltipla; a fonte e o filtro avançado continuam) → PUBLICAR.

**Atenção:** os parâmetros do **relatório** não vêm junto. Eles são criados no relatório (aba PARÂMETROS) e ligados aos do script pelo botão FONTE DINÂMICA.
