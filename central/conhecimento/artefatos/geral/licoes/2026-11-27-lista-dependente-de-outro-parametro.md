---
data: '2026-11-27'
sistema: _geral
status: validada
origem: 2026-11-27-porto-real-entradas-almoxarifado
tags: [parametro, lista-dinamica, filtro-avancado, criterio]
---

# Lista de um parâmetro filtrada por outro parâmetro (ex.: almoxarifados da entidade escolhida)

**Descoberta:** no diálogo do parâmetro (Lista simples → Dinâmica), o botão **FILTROS AVANÇADOS** aceita um script BFC que devolve um `Criterio` e **enxerga os outros parâmetros** em `parametros.<nome>`. O campo "Filtro" do diálogo **não** serve para isso: ele só define em quais colunas a busca digitada procura.

**Erro 1:** `igual(parametros.p_entidade?.selecionado?.valor, ...)` → ao escolher a entidade, a lista dá "Erro ao executar leitura dos dados da fonte ... motivo: Erro interno do servidor". O valor chega como texto.
**Erro 2:** `Long.valueOf(ent.toString())` → "A função toString() não existe" (validação ao salvar o parâmetro).

**Correção (funcionou nos dois cenários, com e sem entidade):**

```groovy
ent = parametros.p_entidade?.selecionado?.valor
retornar Criterio.onde('entidade.id').igual(ent ? Long.valueOf("${ent}") : nulo, [parametro: Criterio.opcional()])
```

`Criterio.opcional()` faz o filtro ser ignorado quando a entidade está vazia (a lista mostra tudo).

**Como fazer no Studio:** no editor de relatório, o filtro avançado é um CodeMirror; no editor de script, é um `textarea`. Cuidado: no editor de script, `document.querySelectorAll('.CodeMirror')` também pega o editor principal. Edite o `textarea` (ou o CodeMirror de dentro do diálogo "Editando filtro avançado") e confira o tamanho do código principal antes de publicar.
