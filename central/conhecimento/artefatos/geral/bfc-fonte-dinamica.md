# Fonte dinâmica v2: esqueleto e API essencial

Fontes: `referencia/studio/scripts-tipos.md`, `referencia/bfc-scripts/api-criterio.md`, `api-fonte-dados.md`, `comandos.md`, e o script de exemplo do relatório de Porto Real (`[TESTE] Relatório por fornecedor e por empenho - RJ`).

## Esqueleto

```groovy
// 1. Estrutura entregue ao relatório (os nomes viram $F{...} no .jrxml)
esquema = [
  unidade: Esquema.caracter,
  empenhoNumero: Esquema.inteiro,
  totalIncorporado: Esquema.numero
]
fonte = Dados.dinamico.v2.novo(esquema)

// 2. Parâmetros (nome no script = nome mapeado em "FONTE DINÂMICA" no relatório)
p_entidade   = parametros.p_entidade.selecionado.valor          // lista/seleção: .selecionado.valor
p_fornecedor = parametros.p_fornecedor.selecionado?.valor ?: nulo // seleção opcional
p_unidade    = parametros.p_unidade.valor ?: nulo                 // texto/data: .valor
p_dataInicial = parametros.p_dataInicial.valor ?: nulo

// 3. Validar entradas: suspender interrompe com uma mensagem para o usuário
se (p_unidade ?: falso) {
  se (p_unidade.size() != 5) { suspender('A unidade deve ter 5 dígitos') }
}

// 4. Datas para critério: formatar como texto ISO
se (p_dataInicial ?: falso) { p_dataInicial = p_dataInicial.formatar("yyyy-MM-dd") }

// 5. Buscar
criterio = Criterio.onde("entidade.id").igual(p_entidade, [delimitador: ""])
  .e("dataAquisicao").maiorOuIgualQue(p_dataInicial, [delimitador: "'"])
dados = Dados.patrimonio.v1.bens.busca(campos: "id, bemValores(vlAquisicao), fornecedor(pessoa(nome))", criterio: criterio)

// 6. Montar linhas e retornar
percorrer (dados) { item ->
  fonte.inserirLinha(unidade: "...", empenhoNumero: 0, totalIncorporado: item.bemValores.vlAquisicao)
}
retornar fonte
```

## Tipos do esquema → Jasper

| Esquema | Classe no .jrxml (`<field class=...>`) |
|---|---|
| `Esquema.caracter` | `java.lang.String` |
| `Esquema.inteiro` | `java.lang.Long` |
| `Esquema.numero` | `java.math.BigDecimal` |
| `Esquema.data` | `java.util.Date` |
| `Esquema.objeto` | `java.lang.Object` |
| `Esquema.lista` | `java.util.List` |

## Busca: `Dados.<ativo>.<versao>.<tema>.busca(...)`

- `campos: "a, b(c, d(e))"`: campos aninhados entre parênteses. O resultado é acessado como `item.b.d.e`.
- `criterio:` aceita texto (`"numero = '1100000000'"`) ou um `Criterio`.
- `ordenacao: "nome asc, data desc"`.
- `primeiro: true` devolve um único registro (ou nulo).
- `parametros: [..]`: parâmetros próprios da operação (variam por tema).
- `valorPadrao: falso`: devolve nulos em vez de valores padrão.
- Para saber quais temas e campos existem, use o ícone **Explorar fontes de dados** no editor de scripts, `conhecimento/<sistema>/fontes.md` e os exemplos em `exemplos/<sistema>/`.

## Criterio

- `Criterio.onde(campo).igual(v)`, `.e(campo)`, `.ou(campo)`.
- Operações: `igual`, `diferente`, `maiorQue`, `maiorOuIgualQue`, `menorQue`, `menorOuIgualQue`, `comecaCom`, `contem`, `contidoEm`, `naoContidoEm`... A lista completa está em `api-criterio.md`, seção "Operações".
- **Valor nulo descarta a condição** (o padrão é opcional). Por isso, filtros opcionais podem ficar sempre no critério. Para exigir o valor, use `Criterio.novo([parametros: Criterio.obrigatorio()])`.
- `[delimitador: "'"]` coloca o valor entre aspas, como em texto e datas. `[delimitador: ""]` deixa o valor sem aspas, como em ids numéricos.

## Comandos

- `percorrer (lista) { item -> ... }`, com `parar()` e `continuar()`.
- `se (cond) { } senao { }`.
- `tentar { } tratar { } finalizar { }`.
- `imprimir x`: aparece no log da execução de **rascunho**. Em fonte dinâmica executada na Custom não há log; veja `operar-studio`.
- `suspender('msg')`: aborta com a mensagem, que aparece no ERRO da execução.
- `retornar fonte`.
- Groovy disponível: `?:`, `?.`, `.take(n)`, `.drop(n)`, `.split()`, `.collect{}`, `.unique()`, `.each{k, v ->}`, mapas `[:]`, interpolação `"${x}"`.
