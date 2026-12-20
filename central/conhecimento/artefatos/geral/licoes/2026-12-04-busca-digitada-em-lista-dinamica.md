---
data: '2026-12-04'
sistema: _geral
status: validada
origem: 2026-12-03-porto-real-bloqueios-desbloqueios
tags: [parametro, lista, busca, filtro, select2, relatorio]
---

# Busca digitada em lista dinâmica: só procura nas colunas de texto do campo "Filtro"

**Erro:** no diálogo de execução, a lista "Número do recurso" só achava pela descrição, e a lista "Número da despesa" trazia sempre todas as despesas do ano, sem considerar o que o usuário digitava.

**Causa:**
- O texto digitado vai ao servidor como `filter=%texto%` (endpoint `.../relatorios-parametros/v1/api/rascunhos/<rascunho>/parametros/<id>/itens`). O servidor aplica esse texto **só nas colunas escolhidas no campo "Filtro"** do parâmetro (abaixo de Valor/Descrição). Campo "Filtro" vazio significa que nada é buscado, e a lista volta inteira.
- O campo "Filtro" só oferece colunas de **texto** (e ids). Um número `Integer`, como `numero` da "Listagem de despesas orçamentárias", não aparece. Nenhum dos 124 ativos com "despesa" no tema tem o número da despesa como texto.
- Colunas formatadas (`numeroFormatado`) também não são filtráveis. Por isso, o recurso se busca por `numero` **sem os pontos** (`1704` acha `1.704.0000.0000`; `1.704` não acha nada).
- O filtro avançado do parâmetro **não recebe o texto digitado**: ele só vê `parametros` (os outros parâmetros do relatório). `binding` e variáveis de busca dão "Variável não declarada" ao salvar.

**Correção / como usar:**
- Lista com número em texto (recurso): no parâmetro do **relatório**, acrescente a coluna no campo "Filtro" (ex.: `descricao` + `numero`) e ponha na dica "Busque pelo número sem pontos (ex.: 1704) ou pela descrição".
- Número inteiro que o usuário precisa digitar (despesa): troque a lista por um parâmetro **Caracter** ("números separados por vírgula", ex.: `24, 25`) no script e no relatório, e separe na fonte:

```groovy
p_despesa = "${parametros.p_despesa?.valor ?: ''}".expressao(~/[^0-9]+/).substituirPor(",").tokenize(",").findAll{ it.size() > 0 }
se (p_despesa.size() > 0) { c += " and bloqueio.despesa.numero in (${p_despesa.join(',')})" }
```

A troca de tipo no relatório não exige mudar o jrxml (os parâmetros só aparecem na linha "Filtros"). O mapeamento da FONTE DINÂMICA continua valendo.

**Como depurar a lista:** chame o endpoint `itens` pelo `$http` da página (`angular.element(document.body).injector().get('$http')`) e veja o que volta. Uma chamada de método inválida no filtro avançado faz a mensagem de erro voltar com os valores interpolados, e assim dá para ver o que o filtro recebe.
