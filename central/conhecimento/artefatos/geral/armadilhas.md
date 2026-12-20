# Armadilhas comuns (todos os sistemas)

Cada item aponta para a lição de origem, quando houver.

## Acumular em mapa: inicie o acumulador em zero

```groovy
// ARRISCADO: pela leitura, o primeiro item entraria duas vezes (não confirmado na saída real)
se (!mapa[chave] ?: falso) { mapa[chave] = valor }
mapa[chave] += valor

// CERTO
mapa[chave] = (mapa[chave] ?: 0) + valor
```
Lição (não validada): `conhecimento/patrimonio/licoes/2026-11-18-soma-duplicada-agrupamento.md`.

## Relatório "concluído" que não atende o pedido

Uma execução sem erro não prova que o relatório está certo. Antes de entregar, passe pela skill `conferir`: cada item do pedido precisa estar ligado a uma coluna ou filtro. No caso de Porto Real, o pedido trazia processo e nota fiscal e o relatório entregue não tinha nenhum dos dois.

## Busca dentro de `percorrer` (N+1)

Fazer `busca(..., primeiro: true)` para cada item (por exemplo, buscar a unidade do organograma de cada bem) multiplica o tempo de execução. Prefira:
- trazer o campo aninhado já na primeira busca (`campos: "organograma(numero, descricao)"`); ou
- guardar em cache num mapa: `cacheUnidade[numero] = cacheUnidade[numero] ?: busca(...)`.

## Delimitador errado no critério

Com o **construtor** `Criterio.onde(...)`: ids numéricos usam `[delimitador: ""]`; textos e datas usam `[delimitador: "'"]`. No **critério em texto**, as datas vão sem aspas (veja abaixo). Datas sempre em `yyyy-MM-dd` (`.formatar("yyyy-MM-dd")`).

## Parâmetro opcional de seleção

`parametros.p_x.selecionado.valor` dá erro quando nada foi selecionado. Use `parametros.p_x.selecionado?.valor ?: nulo`.

## Tipo do campo no esquema × .jrxml

Se o esquema diz `Esquema.inteiro` e o `<field>` diz `java.lang.Integer`, o relatório falha. O certo é `java.lang.Long`. Veja a tabela em `bfc-fonte-dinamica.md`.

## `se (texto)` é verdadeiro para texto vazio

Use `se (x ?: falso)`. Veja `conhecimento/_geral/licoes/2026-11-26-se-texto-vazio-e-verdadeiro.md`.

## Critério em texto: datas sem aspas

`"dataAquisicao >= $dataIni"`, com a data em `yyyy-MM-dd`. Com aspas, a busca devolve "Erro interno do servidor". Veja `conhecimento/_geral/licoes/2026-11-26-data-sem-aspas-no-criterio-texto.md`.

## Credenciais no código

Nunca escreva tokens (`Bearer ...`) ou `user-access` no script: 9 scripts antigos de Patrimônio faziam isso. Use **variáveis de ambiente** (`Variavel.<chave>`, ver `referencia/bfc-scripts/variaveis-ambiente.md`) ou parâmetro do tipo Senha.

## Conferir o arquivo de um script

O resultado (zip) pode ser lido em memória pela página, sem baixar; a lista de execuções não atualiza sozinha; retorno com `chave=valor` é bloqueado no `javascript_tool`. Veja `conhecimento/_geral/licoes/2026-11-30-conferir-resultado-de-script-em-memoria.md`.

## .jrxml sem `<detail>` é recusado pelo Studio

Mesmo um relatório só com crosstab no `<summary>` precisa de `<detail><band height="0"/></detail>`. Veja `conhecimento/_geral/licoes/2026-11-30-jrxml-exige-secao-detail.md`. Para Excel com colunas variáveis, veja `2026-11-30-excel-com-colunas-dinamicas-crosstab.md`.
