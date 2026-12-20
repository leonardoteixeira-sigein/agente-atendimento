# Padrões que funcionam: Tesouraria

Cada padrão cita onde foi visto (`exemplos/tesouraria/<slug>`). Estes padrões vêm dos exemplos válidos (22 da Betha, 31 próprios da Custom); nenhum foi testado ainda numa demanda do agente. As fontes e os campos estão em `fontes.md`.

## Esqueleto da fonte dinâmica

Os 37 relatórios seguem o esqueleto de sempre: `esquema`, `Dados.dinamico.v2.novo(esquema)`, buscas, `fonte.inserirLinha(...)` e `retornar fonte` (`saldo-das-contas-bancarias` usa `return fonte`, linha 135). Listas dentro da linha (assinantes, liquidações, recursos) vão como `Esquema.lista(Esquema.objeto([...]))` em 24 fontes; 3 usam `Esquema.objeto([...])` sem `lista` (`relacao-de-conta-bancaria`, `relacao-de-transferencia-bancaria`, `relatorio-de-transferencia-bancaria`).

```groovy
esquema = [
  numero  : Esquema.inteiro,
  valor   : Esquema.numero,
  listaAssinaturas: Esquema.lista(Esquema.objeto([
    nome: Esquema.caracter, cpf: Esquema.caracter, funcao: Esquema.caracter, complemento: Esquema.caracter
  ]))
];
fonte = Dados.dinamico.v2.novo(esquema);
// ... buscas ...
fonte.inserirLinha(linha);
retornar fonte;
```

Visto em: `nota-de-transferencia-bancaria` (linhas 3–22, 135, 140), `nota-de-pagamento-de-empenho-rj`, `situacoes-das-conciliacoes-rj`.

## Componentes importados

| Componente | Fontes | Funções usadas |
|---|---|---|
| `utilitarios_tesouraria_cloud` (Betha) | 7 ativas: as 3 `nota-da-ordem-de-pagamento-*`, `nota-de-transferencia-bancaria`, `relacao-de-arrecadacoes-rj`, `relacao-de-anulacao-de-arrecadacoes-rj`, `relacao-de-pagamento-do-tesouraria` | `configuracoesCloud(ano)`, `formatacaoMascara`, `formatarCampo`, `formatacoesUtilitarias("CNPJ"/"TELEFONE", x)`, `numeracaoDocumentosLotesOrdem`, `getAssinatura`, `defineAssinatura` |
| `util_tesouraria_cloud_custom` (Custom) | 7: `nota-de-pagamento-da-tesouraria-rj`, `nota-de-pagamento-de-empenho-rj`, `nota-de-transferencia-rj`, `razao-para-conciliacao-bancaria-rj`, `relacao-de-anulacao-de-pagamento-da-tesouraria-rj`, `relacao-de-pagamentos-da-tesouraria-rj`, `tce-rj-deliberacao-277-modelo-21-conciliacao-bancaria` | as mesmas de formatação |
| `utilitarios_contabil_cloud` | 6: `razao-analitico-da-conciliacao-bancaria`, `relacao-de-conta-bancaria`, `relacao-de-ordem-bancaria`, `relatorio-de-ordens-bancarias-pmr`, `relatorio-de-ordens-bancarias-rj`, `relatorio-de-ordem-cronologica-de-empenhos-a-pagar-descontinuado` | `configuracoesCloud`, `formatacaoMascara`, `formatarCampo`, `siaficIdentificacao` |
| `util_filtro_nivel_conteudo` | 3 relatórios de ordens bancárias | `organograma(exercicio, organograma, nivel, conteudo)` |
| `util_service_layer` | `realizar-transferencias-entre-entidades-rj` (script que grava) | `bearerCloud(idEntidade)` |

Máscara de número (recurso, organograma, natureza): pegue a configuração pelo nome, não pela posição.

```groovy
configuracoesOrcamentarias = utilitarios.configuracoesCloud(exercicioAux);
idRecurso = configuracoesOrcamentarias.find{item -> item.configuracao == "RECURSO"};
marcaraRecurso = utilitarios.formatacaoMascara(idRecurso);
numeroRecurso = utilitarios.formatarCampo(marcaraRecurso, pagEmp.pagamento.empenho.recursoVinculo.recurso.numero);
```

Visto em: `nota-de-pagamento-de-empenho-rj` (linhas 202–229), `nota-de-transferencia-bancaria` (linhas 95–98). Ao copiar, o componente precisa existir na entidade.

## Ler os parâmetros

- Lista simples: `parametros.entidade.selecionado?.valor?:nulo`. Múltipla: `parametros.numero?.selecionados?.valor?:nulo`, usada com `.join(", ")`.
- Data: `parametros.dataFim?.valor?:nulo` e depois `.formatar('yyyy-MM-dd')` (`nota-de-transferencia-bancaria`, linhas 27–43) ou `Datas.formatar(p, 'yyyy-MM-dd')` (`relacao-de-arrecadacoes-rj`, linhas 54–55).
- **Exercício é o id da LOA** em 9 fontes: traduza para o ano antes de usar (`nota-de-pagamento-de-empenho-rj`, linha 82; `tce-rj-deliberacao-277-modelo-21-conciliacao-bancaria`, linha 43).

```groovy
exercicio = Dados.contabilidade.v1.loa.busca(criterio: "id = $exercicio", campos: "exercicio.ano", primeiro:true).exercicio?.ano?:0;
```

- Lista virada em texto sem colchetes: `("" + entidade).expressao(~/[\[\]]/).substituirPor('')` (`iemr-ordem-cronologica-de-empenhos-a-pagar-descontinuado`, linha 38; `relacao-de-arrecadacoes-rj`, linha 60) ou `.substituir("[","").substituir("]","")` (`razao-para-conciliacao-bancaria-rj`, linha 33). `join` é mais claro.

Nomes mais comuns (contados nas fichas dos 37 relatórios): `entidade` 23, `exercicio` 14, `id` 13, `dataFim` 11, `assinatura` 11, `mes` 8, `p_assinatura` 6, `data` 6, `contas` 6, `ass_tesoureiro`/`ass_contador` 6 (TCE-RJ), `pacotes` 5, `organograma` 5, `dataInicio` 5, `entidadeId` 4, `p_entidade` 4, `p_exercicio` 4, `recurso`/`p_recurso` 4 cada. Nos scripts de remessa: `configuracaoId` e `pacotesIds` (ou `pacoteId`), que o sistema preenche (ver "Remessa bancária").

## Nota emitida pelo sistema × pelo Studio (parâmetro `id`)

13 relatórios leem `parametros.id.selecionados.valor`. Quando o Tesouraria emite a nota a partir da tela (pagamento, pacote, transferência), `id` traz os ids selecionados. Emitido à mão, o primeiro valor é 0 e o relatório usa os outros parâmetros (entidade, exercício, número, datas).

```groovy
listaIdsPagamentos = parametros.id.selecionados.valor;
ehAmbienteSistema = true;
se(Integer.valueOf(listaIdsPagamentos[0]) == 0){
  ehAmbienteSistema = false;
  se(numeroPagamento == nulo || exercicio == 0 || entidade == nulo){ ehValido = false; }
  senao{ numeroPagamento = numeroPagamento.unique().join(","); }
}senao{
  listaIdsPagamentos = listaIdsPagamentos.join(",");
}
// critério
se(!ehAmbienteSistema){ criterio = "pagamento.exercicio.ano = $exercicio and pagamento.numeroCadastro.numero in ($numeroPagamento) and pagamento.entidade.id = $entidade" }
senao{ criterio = "pagamento.id in ($listaIdsPagamentos)" }
```

Visto em: `nota-de-pagamento-de-empenho-rj` (linhas 79–112, 185–189), `nota-de-transferencia-bancaria` (linhas 29, 38–40, 71–74), `relacao-de-pagamento-do-tesouraria` (linhas 96–97, 135–151), `nota-de-pagamento-da-tesouraria-rj` (linhas 66–85, com `suspender` quando falta parâmetro). O id pode ser do pagamento, do pacote ou da transferência, conforme a tela. `nota-da-ordem-de-pagamento-com-numero-das-liquidacoes` explica no comentário inicial (linhas 7–12) por que a versão do Tesouraria não pode ser trocada pela da Contabilidade.

## Filtros de período, entidade e conta bancária

**Entidade**: `entidade.id = $entidade` na maioria; nas fontes aninhadas o caminho muda (`pagamento.entidade.id`, `pacote.entidade.id`, `anulacao.entidade.id`, `liquidacao.empenho.entidade.id`, `retencaoVinculo.entidade.id`, `vencimento.entidade.id`). Em `saldoBancario` é `entidadeId` (`demonstrativo-das-contas-banco-tc-02`, linha 97; `razao-analitico-da-conciliacao-bancaria`, linha 333). `nota-da-ordem-de-pagamento-rj` cai para `contextoExecucao.idEntidade` quando o parâmetro vem vazio (linha 115).

**Consolidado**: com "S", `demonstrativo-das-contas-banco-tc-02` busca todas as entidades em `Dados.contabilidade.v1.entidades` (linhas 38–47); com "NÃO" sem entidade, `relatorio-de-transferencia-bancaria` suspende (linhas 43–45).

**Período**: pela data do movimento que o relatório mostra. Pagamento: `pagamento.data`; baixa de transferência: `baixa.data` (`nota-de-transferencia-rj`, linha 110); despesa extra: `despesaExtra.baixa.data`; anulação: `anulacao.data` ou `anulacaoPagamento.anulacao.data`; arrecadação: `receitaArrecadacao.arrecadacao.data`; conciliação: `dataInicial >= X and dataFinal <= Y` (`situacao-da-conciliacao-bancaria`, linha 130).

**Mês/ano em período**: três jeitos.

```groovy
dataIni = Datas.data(ano, Numeros.numero(mes), 1).formatar('yyyy-MM-dd');
dataFin = (Datas.data(ano, Numeros.numero(mes), 1) + 1.mes - 1.dia).formatar('yyyy-MM-dd')   // situacoes-das-conciliacoes-rj, linhas 30–31
data_final = Datas.adicionaDias(Datas.adicionaMeses(data_inicial, 1), -1);                     // tce-rj-...-modelo-21-conciliacao-bancaria, linha 53
```

`situacao-da-conciliacao-bancaria` escreve um `se` por mês (linhas 27–74); prefira os dois acima.

**Conta bancária**: `contaBancariaEntidade.id in (...)` (`razao-analitico-da-conciliacao-bancaria`, linha 384; pacotes em `relatorio-de-ordens-bancarias-rj`, linha 248); `conciliacaoBancaria.contaBancariaEntidade.id in ($contas)` nas pendências (TCE-RJ, linha 103); `receitaArrecadacao.arrecadacao.contaBancariaEntidade.id in (...)` (`relacao-de-arrecadacoes-rj`, linha 227); `pagamentoLiquidacao.pagamento.baixa.contaBancariaEntidade.id in (...)` (`relacao-de-anulacao-de-pagamento-da-tesouraria-rj`, linha 292); nas transferências, as duas pontas: `(contaBancariaDestino.id in ($p_conta) or contaBancariaOrigem.id in ($p_conta))` (`relacao-de-transferencia-bancaria`, linha 113). Para descartar lançamento sem conta: `contaBancariaEntidade.id > 0` (`razao-analitico-da-conciliacao-bancaria`, linha 373; `razao-para-conciliacao-bancaria-rj`, linha 84).

**Conta vigente no período**: `contasBancarias.vigencias` com `dataInicial <= fim` e, no valor lido, `dataFinal >= início ou dataFinal == 1800-01-01` (`situacoes-das-conciliacoes-rj`, linha 77). Conta ativa no critério: `dataFinal is null` (`relacao-de-conta-bancaria`, linha 94). Conta aberta: `conta.situacao = 'ABERTA'` (`situacao-da-conciliacao-bancaria`, linhas 108–111).

**Restos a pagar**: `liquidacao.empenho.exercicio.ano < $exercicio`; do exercício: `>= $exercicio` (`relacao-de-pagamentos-da-tesouraria-rj`, linhas 267–270).

## Datas no critério

**Sem aspas.** 30 dos 37 relatórios filtram data no critério em texto e **todos** usam `yyyy-MM-dd` sem aspas; nenhum `*.groovy` do Tesouraria põe data entre aspas (grep por `data... >= '$`). Os outros 7 não filtram data no critério (`saldoBancario` recebe o período em `parametros:`). Mesma regra da lição `conhecimento/_geral/licoes/2026-11-26-data-sem-aspas-no-criterio-texto.md`.

```groovy
criterioTransferencias = "exercicio.ano = $exercicio and entidade.id = $entidade and baixa.data >= $dataIni and baixa.data <= $dataFim";   // nota-de-transferencia-rj, linha 110
criteriosConfig += " and data >= ${dataInicio.formatar('yyyy-MM-dd')}";                                                                  // relatorio-de-ordens-bancarias-rj, linha 240
criterioContas = "credor.id = $idCredor and (conta.dataFechamento is null or conta.dataFechamento >= ${dataPagamento.format('yyyy-MM-dd')})";  // nota-da-ordem-de-pagamento-rj, linha 554
```

Também em: `custom-busca-por-pendencias-manuais-de-conciliacao` (linha 20), `razao-para-conciliacao-bancaria-rj` (linhas 83–626), `relacao-de-pagamentos-da-tesouraria-rj` (linha 264), `situacoes-das-conciliacoes-rj` (linha 113), `tce-rj-deliberacao-277-modelo-21-conciliacao-bancaria` (linha 95).

**Com aspas** vão os textos e enums: `tipoConta='POUPANCA'` (TCE-RJ modelo 21, linha 97), `arrecadacao.situacao != 'EM_ELABORACAO'` (`razao-para-conciliacao-bancaria-rj`, linha 309), `transacaoFinanceira.tipo = 'ORDEM_BANCARIA'` (`relatorio-de-ordens-bancarias-rj`, linha 233), `grupoConfiguracaoAssinatura.descricao = '$assinatura'`, `recurso.numero in ('${p_numRecurso.join("', '")}')` (`razao-analitico-da-conciliacao-bancaria`, linha 175).

**Fonte com período em parâmetros**: `saldoBancario` recebe as datas como texto no mapa `parametros`:

```groovy
Dados.contabilidade.v1.saldoBancario.busca(criterio: "entidadeId in (${entidades.join(',')})", campos: camposAnterior,
                                           parametros: [dataInicial: p_data, dataFinal: p_data_fim]);
```

Visto em: `demonstrativo-das-contas-banco-tc-02` (linha 106), `saldo-das-contas-bancarias` (linha 53), `razao-analitico-da-conciliacao-bancaria` (linha 344).

## Valores vazios e enums

- Data vazia lida da fonte vem como 1800-01-01: conciliação em elaboração (`dataFechamento == Datas.data(1800,01,01)`, `situacao-da-conciliacao-bancaria`, linhas 106 e 136); baixa sem data (`baixa.data.ano != 1800`, `nota-de-transferencia-bancaria`, linha 123).
- Descrição de um enum: `$campo.descricao`, por exemplo `icbp.conciliacaoBancaria.$tipoConta.descricao` (`custom-busca-por-pendencias-manuais-de-conciliacao`, linha 41), `v.tipoMovimentacao.tipoMovimentacaoConciliacaoBancaria.$tipo.descricao` (`custom-analisador-de-regularizacoes`, linha 21), `ile.camposAdicionais.padrao.$status_pg?.descricao` (`relatorio-de-ordem-cronologica-de-empenhos-a-pagar-descontinuado`, linha 131).
- Enum com chave e valor: `mov.tipoRegistro.value == "PAG"`, `mov.tipoRegistro.key in ['ARRECADACAO_ORCAMENTARIA', ...]` (`razao-analitico-da-conciliacao-bancaria`, linhas 421–424 e 470).

## Listas grandes no `in (...)`: `collate`

```groovy
idsPag.collate(100).each{ loteIds ->
  Dados.contabilidade.v1.pagamentosEmpenhos.busca(criterio:"empenho.entidade.id = $entidade and id in (${loteIds.join(', ')})", campos: "id, empenho.especificacao, baixa(numeroDocumento)").each{ ... }
}
```

Visto em: `razao-analitico-da-conciliacao-bancaria` (linhas 426–451; o comentário `FIX TES-20951`, linhas 408–413, troca buscas uma a uma por lotes para não estourar o tempo), `relacao-de-conta-bancaria` (linha 122), `relacao-de-pagamento-do-tesouraria` (lotes de 50, linhas 927–969).

## Padrão: notas de pagamento

Uma linha por pagamento (ou pacote), com listas de liquidações, recursos, retenções e assinantes.

1. Pagamento: `recursos.pagamentos` (`nota-de-pagamento-de-empenho-rj`, linha 150) ou `pagamentosVinculosLiquidacoes` (`nota-da-ordem-de-pagamento-rj`, linha 163). A segunda devolve uma linha por liquidação; `nota-da-ordem-de-pagamento-rj` pula repetidos comparando com `idPagamentoAnt` (linhas 264–270, 775).
2. Credor pelo `empenho.identificador` (diária, precatório, dívida; ver `fontes.md`).
3. Por liquidação: pago antes, anulado, retido.

```groovy
criterioPagLiqAnt = "liquidacao.id = $idLiquidacaoAux and pagamento.data <= $dataPagamentoAux and (pagamento.numeroCadastro.numero < $numeroPagamentoAux and pagamento.exercicio.ano = $exercicioAux or pagamento.exercicio.ano < $exercicioAux)"
criteriosAnlLiquidacoes = "liquidacao.id = $idLiquidacaoAux and anulacao.data < $dataPagamentoAux"
criteriosRetLiquidacoes = "liquidacao.id = $idLiquidacaoAux"
```

Visto em: `nota-de-pagamento-de-empenho-rj` (linhas 350–385; atenção aos erros listados abaixo).
4. Restos a pagar pagos até a data: `movimentacaoContabilEmpenho` com `dataMovimentacao <= X` e os campos `valorPagoRestosPagar(Nao)Processados`, `valorBaixadoBruto`, `valorRetidoBruto` e anulados (`nota-da-ordem-de-pagamento-rj`, linhas 588–604).
5. Conta do credor vigente na data: `contasBancariasCredores` com `conta.dataFechamento is null or >= data` (`nota-da-ordem-de-pagamento-rj`, linha 554).
6. Nota de despesa extra: `despesasExtras` → `classificacoesDespesasExtras` → `recursos.classificacoesDespesasExtras` e `origensClassificacoesDespesasExtras` → anulações, retenções, comprovantes (`nota-de-pagamento-de-despesa-extra-rj`, linhas 155–392).
7. Nota por pacote: `documentosPagamentos.empenhos` e `.despesasExtras` do pacote → `identificadorContabil` → `pagamentosVinculosLiquidacoes` com `pagamento.id in (...)` (`nota-de-pagamento-da-tesouraria-rj`, linhas 143–190 e 262–305).

## Padrão: relação de pagamentos e ordens bancárias (por pacote)

Partem de `pacotesPagamentos` (pelo `id` vindo do sistema ou por entidade/número/período) e percorrem os quatro tipos de documento: `documentosPagamentos.empenhos`, `.subempenhos`, `.despesasExtras`, `.devolucoesReceitas`, sempre com `pacote.id in ($idsPacotesAux)`. Visto em: `relacao-de-pagamento-do-tesouraria` (linhas 135–151, 253, 423, 600, 769), `relatorio-de-ordens-bancarias-rj` (linhas 203–248, 430, 620, 786, 940).

- Ordem bancária = pacote com `transacaoFinanceiraExercicio.transacaoFinanceira.tipo = 'ORDEM_BANCARIA'` (`relatorio-de-ordens-bancarias-rj`, linha 233).
- Organograma do documento: pelo `documento.idOrigem` em `empenhos`, `subempenhos`, `classificacoesDespesasExtras` ou `receitasDevolucoes` (`relacao-de-pagamento-do-tesouraria`, linhas 927–969).
- Se o exercício usa ordem de baixa (`parametrosOrcamentarios.utilizaOrdemBaixa`), o número da liquidação sai de `pagamentosVinculosLiquidacoes` pelo número/ano do pagamento (`relatorio-de-ordens-bancarias-rj`, linhas 5 e 480).
- Sem nenhum parâmetro, `relacao-de-pagamento-do-tesouraria` não gera nada (`gerarConteudoRelatorio = false`, linha 151) em vez de trazer tudo.

## Padrão: remessa bancária (CNAB 240 e OBN600) e retorno (OBN350)

Os scripts de remessa recebem do sistema `configuracaoId` e `pacotesIds` (lista; `parametros.pacotesIds.selecionados.valor.join(',')`) ou `pacoteId` (CEF VanPix e Itaú). Passos, em `cnab-240-bb-pagto-fornecedores`:

1. Pacote e conta pagadora: `pacotesPagamentos` com `id in ($pacoteId)` (linha 133); configuração do convênio em `contasBancariasEntidades.camposAdicionais.padrao(convenio, codCompromisso, paramTransmissao)` (linha 194).
2. Endereço da entidade no header: `Dados.suite.licenciamento.v1.entidades` (linhas 251–253).
3. Documentos do pacote, por tipo (linhas 546, 732, 901, 1070), cada um com o endereço do credor (`enderecos`, `credor.id`) e a natureza jurídica (`credores`).
4. Anulação: `anulacoes.pagamentosEmpenhos` com `pagamento.id = identificadorContabil`. Só conta a anulação com data igual ou anterior à do pacote; se zerar o valor, o documento sai da remessa (`continuar()`). Comentário `@TES-20813`, linhas 575–594.
5. Arquivo de largura fixa: `Arquivo.novo('pagamentos_...rem')` (linha 538), campos completados com `Caracteres.repetir('0'/' ', n)`, `Resultado.arquivo(arquivo)` (linha 1267). Itaú usa `Arquivo.novo(..., 'txt', [encoding:'UTF-8', lineSeparator:'Windows'])` (`cnab-240-itau-pagto-fornecedores`, linha 259); OBN600 usa `windows-1252` (`obn600-bb-pagto-fornecedores`, linha 19).

Variantes: "individual por liquidações" põe o `idPagamento` na chave do agrupamento para gerar um registro A/B por pagamento, sem juntar por credor e conta (`cnab-240-bb-pagto-fornecedores-individual-por-liquidacoes`, linhas 644, 821, 990, 1157). As versões "(múltiplos pacotes)" têm o mesmo código das simples.

**OBN600** grava o sequencial do arquivo numa fonte adicional antes de gerar o arquivo (ver "Scripts que gravam"). O header marca `TESTE` quando a variável de ambiente `arquivoTesteObn` está ligada (`obn600-bb-pagto-fornecedores`, linhas 23 e 162).

**OBN350 (retorno)** é relatório: lê o arquivo do parâmetro com `Arquivo.ler(p_arquivo, 'txt')`, percorre com `contemProximaLinha()`/`lerLinha()` e corta posições com `subTexto(inicio, tamanho)`; confere cada ordem com `documentosPagamentos.empenhos` (`obn-350-arquivo-retorno-de-remessa`, linhas 3, 32–53, 126).

## Padrão: conciliação bancária

**Situação da conciliação por conta e mês** (`situacao-da-conciliacao-bancaria`, linhas 108–176):
1. Contas abertas da entidade.
2. Conciliação do mês: se houver, "em elaboração" (`dataFechamento` 1800) ou "concluída".
3. Sem conciliação: procura movimento em `Dados.tesouraria.v1.movimentacoes.financeiras` no mês (excluindo ajustes, depósito/saque em dinheiro e retenções) → "não iniciada (com movimentação)" ou "(sem movimentação)".
4. Conta com vigência encerrada antes do mês sai do relatório.

`situacoes-das-conciliacoes-rj` faz o mesmo por tipo de aplicação (`contasBancarias.vigenciasTipoAplicacao`, linhas 91–153), com a conta corrente como tipo `id: 0` e critério `tipoAplicacaoExercicio.tipoAplicacao.id is null`.

**Razão da conciliação**: saldo anterior em `saldoBancario` + movimentos do período.
- `razao-analitico-da-conciliacao-bancaria`: movimentos de `movimentacoes.financeiras` (linhas 372–406), saída quando `fator == 'NEGATIVO'` (linha 505), complemento (documento, especificação) buscado em lotes por `idRegistro`.
- `razao-para-conciliacao-bancaria-rj`: soma tudo desde 1º de janeiro (`dataComeco`, linha 40) a partir das fontes contábeis (pagamentos, anulações, despesas extras, arrecadações, transferências) e calcula o saldo anterior a `data_ini` por conta.

**Pendências (TCE-RJ Deliberação 277, modelos 2 e 21)**: `conciliacoesBancariasPendencias` do mês, somadas por conciliação em débitos e créditos, separando exercício anterior (`p.data < Datas.data(exercicio,1,1)`) e atual (`tce-rj-deliberacao-277-modelo-21-conciliacao-bancaria`, linhas 93–150). Os "quadro 1/2" são o mesmo relatório filtrando só débitos ou só créditos (o diff entre os dois do modelo 2 tem 6 linhas).

**Regularizações e pendências manuais** (Custom): `dataRegularizacao` no período (`custom-analisador-de-regularizacoes`, linha 7, script que só imprime); pendências com `tipoMovimentoOrigem is null` (`custom-busca-por-pendencias-manuais-de-conciliacao`, linha 20).

## Padrão: ordem cronológica de pagamentos

Só nos dois relatórios `[DESCONTINUADO]`. Valor a pagar por liquidação:

```groovy
valorAPagar = ile.valor - anulacaoLiq - (pago - pagoAnul) - (retencao - retencaoAnul)
```

`relatorio-de-ordem-cronologica-de-empenhos-a-pagar-descontinuado`, linha 99. Vencimento: `vencimentos.vencimento.data` (`tipoVencimento == "CAMPO_DATA_VENC"`) ou data da liquidação + `diasVencimento` (linha 128). Categoria pelo campo adicional do empenho `cat_Ordem` (linha 68). Os campos adicionais são do cliente: confira na entidade antes de copiar.

## Padrão: transparência (extrato bancário para o Transparência Fly)

Três scripts encadeados, todos da Betha:
- `1-enviar-dados-para-o-transparencia-fly` lê `parametroTransparencia` (chave de acesso, e-mail, CNPJ), consulta a API do Transparência e chama dois componentes por `Scripts.transparencia.tesouraria.extrato.geraarquivo.executar(...)` e `...enviadados.executar(...)` (linhas 63 e 70).
- `2-geracao-arquivo-para-transparencia` monta o TXT do extrato com `movimentacoes.bancarias` + `saldoBancario` e devolve o arquivo (só leitura). Pela função, deve ser o `geraarquivo`; não confirmado.
- `3-servico-transparencia` envia o arquivo e atualiza o parâmetro. Pela função, deve ser o `enviadados`; não confirmado.

## Cabeçalho da entidade

Não há uma fonte de cabeçalho única. Os relatórios pegam a entidade do próprio registro:
- `pagamento.entidade.nome`/`.cnpj` (`nota-da-ordem-de-pagamento-rj`, linhas 226–227), `pacote.entidade(id, cnpj, nome)` (`relacao-de-pagamento-do-tesouraria`, linha 127), `entidade.cnpj` da transferência com `utilitarios.formatacoesUtilitarias("CNPJ", ...)` (`nota-de-transferencia-bancaria`, linha 127), `entidade.nome` da conciliação (TCE-RJ).
- `Dados.suite.licenciamento.v1.entidades` só é consultada nos CNAB (endereço para o header do arquivo). Os 5 relatórios que a declaram não a usam.

## Assinantes

`Dados.contabilidade.v1.assinatura` em 18 relatórios, sempre com `campos: "assinante(nome, cpfFormatado, funcao, complemento)"` e `ordenacao: "assinante.ordem asc"`. Três formas de achar o grupo:

1. **Pelo id do grupo (parâmetro)**, com `= 0` para não trazer ninguém quando vazio:

```groovy
se (codigoAssinatura != nulo){ criteriosAssinantes = "grupoConfiguracaoAssinatura.id = $codigoAssinatura"; }
senao{ criteriosAssinantes = "grupoConfiguracaoAssinatura.id = 0"; }
```

Visto em: `situacoes-das-conciliacoes-rj` (linhas 36–40), `situacao-da-conciliacao-bancaria` (linhas 81–85), `relacao-de-transferencia-bancaria` (linhas 7–11), `demonstrativo-das-contas-banco-tc-02` (linhas 66–74).

2. **Pela descrição do grupo**, com um padrão quando o parâmetro vem vazio: `"entidade.id = $entidade and grupoConfiguracaoAssinatura.descricao = '$assinatura'"`, padrão `"Pagamento"` (`nota-de-pagamento-de-empenho-rj`, linhas 83 e 302; `nota-de-pagamento-de-despesa-extra-rj`, linhas 106 e 408), `"PAGAMENTO"` (`nota-de-pagamento-da-tesouraria-rj`, linhas 59 e 115; `relacao-de-pagamentos-da-tesouraria-rj`, linhas 104 e 120), `"Transferência"` (`nota-de-transferencia-rj`, linhas 42 e 68). O nome do grupo varia por cliente.

3. **Emitido pelo sistema, por palavra-chave**: lista os grupos da entidade e escolhe o que tem "Nota"/"Ord" e "Pag" na descrição (`nota-da-ordem-de-pagamento-rj`, linhas 626–656), ou `utilitarios.getAssinatura(codigo, ehCadastro, ordem, ['TRANSFER','NOTA','BANC'])` (`nota-de-transferencia-bancaria`, linhas 45–50; `relacao-de-pagamento-do-tesouraria`, linha 229 com `['PAG','NOTA','TODAS']`).

Relatórios TCE-RJ usam `Dados.contabilidade.v1.responsaveis` por id (tesoureiro e contador: nome, CRC em `registro`, matrícula em campo adicional) (`tce-rj-deliberacao-277-modelo-21-conciliacao-bancaria`, linhas 78–89).

## Parâmetro obrigatório e resultado vazio: `suspender`

```groovy
suspender("Para emissão deste relatório deve ser informado um exercício, um intervalo de datas ou o número de uma ou mais ordens de pagamento!");
suspender 'Data Inicial e Data Final devem pertencer ao mesmo exercício!'
```

`nota-da-ordem-de-pagamento-rj` (linha 126), `razao-analitico-da-conciliacao-bancaria` (linha 73). Usado em 11 relatórios, entre eles `nota-de-pagamento-da-tesouraria-rj`, `nota-de-transferencia-bancaria`, `demonstrativo-das-contas-banco-tc-02`, `relatorio-de-transferencia-bancaria`, `relatorio-de-ordens-bancarias-rj`.

## Erros nos exemplos (não copie)

- `nota-de-pagamento-de-empenho-rj`, linhas 362 e 373: `valorPagLiqAnt = pagLiqAnt.valor` e `valorAnlLiq = anlLiquidacao.anulacao.valor` sobrescrevem em vez de somar. Com dois pagamentos anteriores (ou duas anulações) da mesma liquidação, só o último conta. A linha 384 (retenções) soma certo com `+=`.
- `nota-de-pagamento-de-empenho-rj`, linha 89: `listaValoresLiq = []` é criada uma vez, fora do laço de pagamentos, e só recebe `<<` (linha 389). Emitindo vários pagamentos juntos, cada nota leva as liquidações das anteriores. Além disso, emitida pelo sistema, a busca de liquidações usa `pagamento.id in ($listaIdsPagamentos)` (todos os selecionados, linha 335) dentro do laço de cada pagamento. `valorPagamentoTotal` (linha 399) também acumula entre notas.
- `nota-da-ordem-de-pagamento-rj`, linhas 403–421: as "especificações" de cada pagamento são buscadas com o critério do lote inteiro (período ou ids selecionados), não com o pagamento da linha; cada nota lista as liquidações de todos os pagamentos. Nas linhas 425 e 428, o ano mostrado no número da liquidação vem de `pagamento.data`, não de `liquidacao.exercicio.ano`; e a linha 428 lê `liquidacoes.pagamento.empenho.especificacao`, que não está nos campos pedidos (linha 401).
- `relatorio-de-ordens-bancarias-rj`, linha 465 (e 650, 825, 967); `relacao-de-ordem-bancaria` e `relatorio-de-ordens-bancarias-pmr`, linha 464: `criterioEmpenhoAux = criterioEmpenho += " and id = $idOrigem"` dentro do `percorrer`. O `+=` altera `criterioEmpenho`, então o segundo documento procura `id = A and id = B`, não acha e é pulado. Com filtro de organograma por movimentação, só o primeiro documento de cada tipo passa. Nas linhas 452–457, se os dois parâmetros de organograma vierem preenchidos, as duas condições são coladas sem `and`.
- `cnab-240-bb-pagto-fornecedores`, linhas 649 e 824 (e nas cópias: `-multiplos-pacotes`, `-individual-por-liquidacoes*` linha 651, `cnab-240-cef-pagto-fornecedores` linhas 939 e 1161, `-vanpix` 380 e 1065, `cnab-240-itau-pagto-fornecedores-versao-2` 360 e 1054): `se (anulacaoTotal = 'N')` é atribuição, não comparação. Aqui não muda o resultado, porque o pagamento totalmente anulado já saiu antes com `continuar()`. Corrigido para `==` em `cnab-240-bb-pagto-fornecedores-individual-por-liquidacoes`, linha 827.
- `obn600-bb-pagto-fornecedores` (e `-multiplos-pacotes`), linha 447: `totalValOB = Caracteres.esquerda(totalSequencial,13)` grava na variável errada (devia truncar `totalSequencial`). Linha 473: `imprimir 'Token: ' + token` escreve a chave de integração no log.
- `1-enviar-dados-para-o-transparencia-fly`, linha 57: `!databaseTransparenciaId == 0` compara um booleano com 0 e nunca é verdadeiro; a falta do database não suspende. Linha 41: imprime a chave de acesso do Transparência no log.
- `tce-rj-deliberacao-277-modelo-21-conciliacao-bancaria`, linha 67: `configuracoesCloud[2]` pega a máscara do recurso pela posição. Use `find{ it.configuracao == "RECURSO" }`. Linhas 82 e 89: `fonteTesoureiro.camposAdicionais` e `fonteContador.camposAdicionais` sem `?.`; se o assinante não for escolhido (`id = 0`), pode dar erro (não confirmado).
- `situacao-da-conciliacao-bancaria`, linha 34: `Datas.data(ano,02,29)` em ano não bissexto. O comentário diz que o sistema ajusta; não confirmado. Use `+ 1.mes - 1.dia`.
- `relatorio-de-transferencia-bancaria`, linhas 32–36: lê `pPeriodoInicial`, `pPeriodoFinal` e `pMascara`, que não estão na lista de parâmetros da ficha. Se não existirem no relatório, o filtro de período nunca entra e as colunas de conta saem vazias (`pMascara` nulo). `pFinalidade` (linha 38) é lido e nunca usado. A linha 146 compara `situacao == 'Paga'`; não confirmado se o valor da fonte é esse.
- `iemr-ordem-cronologica-de-empenhos-a-pagar-descontinuado`, linha 51, e `relatorio-de-ordem-cronologica-de-empenhos-a-pagar-descontinuado`, linha 41: `vencimento.entidade.id = $entidade` com parâmetro de múltiplas entidades (vira `= 1, 2`). Os mapas são indexados só pelo número da liquidação (`iemr...`, linhas 45 e 55), misturando entidades e exercícios.
- `realizar-transferencias-entre-entidades-rj`: se a arrecadação falhar (linha 165), a despesa extra criada antes (linha 91) fica gravada, sem desfazer. Os laços de espera (linhas 100–103 e 158–161) chamam a API sem pausa. A especificação leva aspas duplas literais (linhas 51 e 123).
- `nota-de-pagamento-de-empenho-rj`, linhas 117 e 135: busca todos os endereços e telefones do banco, sem critério, para montar um mapa. Filtre por `credor.id` (como `nota-da-ordem-de-pagamento-rj`, linha 533).
- Busca sem entidade: `relatorio-de-ordens-bancarias-rj`, linhas 480, 494 e 662 (`pagamento.numeroCadastro.numero = X and pagamento.exercicio.ano = Y`); `obn-350-arquivo-retorno-de-remessa`, linha 47 (`pacote.numero = $pacote`; a linha 126 faz certo, com entidade e exercício). Num banco com várias entidades, pode trazer registro de outra.

## Relatórios com efeito colateral

`python ferramentas/classificar.py` marca 3 fontes de relatório. **As três são falso alarme**: o mesmo nome de variável guarda o tema e, depois, o item do `percorrer`; o classificador lê `<item>.data.formatar(...)` como operação no tema.
- `nota-da-ordem-de-pagamento-rj`, linhas 425 e 428: `liquidacoes` recebe `Dados.contabilidade.v1.pagamentosVinculosLiquidacoes` (linha 400), vira resultado da busca (421) e nome do item (`percorrer(liquidacoes){ liquidacoes -> ...}`, 422). `liquidacoes.pagamento.data.formatar("yyyy")` só formata data.
- `nota-de-pagamento-de-despesa-extra-rj`, linhas 189, 192, 269, 275: `despesaExtra` (linha 155 → item na 174) e `orgensClassifDE` (246 → item na 257). São `formatar("dd/MM/yyyy")` de data e `esquerda(2)`/`direita(3)` de texto.
- `nota-de-pagamento-de-empenho-rj`, linha 343: `pagLiq` (linha 327 → item na 341). `pagLiq.liquidacao.data.formatar("yyyy-MM-dd")`.

Nenhuma fonte de relatório do Tesouraria usa `Http`, `Email`, `Notificacao` ou `Scripts.*.executar` (grep nos 37 `fonte.groovy`). Os `Scripts.<componente>.importar()` só importam funções de formatação. `Arquivo` aparece em um relatório só para ler: `obn-350-arquivo-retorno-de-remessa` (`Arquivo.ler(p_arquivo, 'txt')`, linha 3).

## Scripts que gravam (não executar no cliente)

`python ferramentas/classificar.py` em cada `script.groovy`: **6 gravam, 10 só leitura** (16 scripts).

| Script | O que faz de fato |
|---|---|
| `1-enviar-dados-para-o-transparencia-fly` | Lê chave de acesso, e-mail e CNPJ em `parametroTransparencia`, faz GET em `https://e-gov.betha.com.br/transparencia-importacao-rest/getdatabaseentidade` e executa dois scripts com `Scripts.transparencia.tesouraria.extrato.geraarquivo.executar(...)` e `...enviadados.executar(...)` (linhas 63 e 70). O segundo envia o extrato bancário da entidade para o portal (ver `3-servico-transparencia`). Publica dados do cliente num serviço externo. |
| `3-servico-transparencia` | Compacta o arquivo recebido e faz dois POST multipart para o Transparência: `enviarViewsCompetencia` (envia a view `vw_tsp_extrato_bancario`, linha 53) e `finalizaEnvioViewCompetencia` (linha 66). Se der certo, **grava no sistema**: `parametroTransparencia.atualiza(parametros: [id: parametroId], conteudo: dataHoraEnvio)` (linha 73). |
| `custom-criar-grupos-de-permissoes-tesouraria` | POST em `https://plataforma-autorizacoes.betha.cloud/user-accounts/v0.1/api/management/groups` (linhas 148, 165, 204): **cria três grupos de permissões** ("Consulta", "Pagamento", "Tesouraria") na entidade. As credenciais vêm de parâmetros (`authorization`, `appContext`, `userAccess`, linhas 7–9); não há credencial escrita no código. |
| `obn600-bb-pagto-fornecedores` | Gera o arquivo OBN600 do Banco do Brasil (só leitura nessa parte), mas antes faz POST multipart em `https://ctb-fontes-dados.betha.cloud/contabilidade/fontes-adicionais/configuracoes/fonteAdicionalSequencialRemessaBancaria/dados` com `chaveIntegracao` (linhas 453–469): **grava o novo sequencial de remessa** na fonte adicional do cliente. Roda sempre, porque `fonteCSV = true` (linha 3). A chave vem de `Variavel.CHAVE_INTEGRACAO` (linha 78), não está no código, mas é impressa no log (linha 473). |
| `obn600-bb-pagto-fornecedores-multiplos-pacotes` | Código idêntico ao anterior (mesmo POST, mesma gravação do sequencial). |
| `realizar-transferencias-entre-entidades-rj` | Pela service layer da Contabilidade (`https://contabil-sl.cloud.betha.com.br/contabil/service-layer/v2/api/`), com token de `utilitariosService.bearerCloud(entidade)`: POST `despesas-extras` na entidade de origem (**cria despesa extra com baixa**, linha 91) e POST `arrecadacoes-extras` na entidade de destino (**cria arrecadação extra**, linha 149). Acompanha o lote por GET em `lotes/<id>`. Movimenta dinheiro entre contas de duas entidades. |

Os 10 "só leitura", conferidos no código:
- `cnab-240-bb-pagto-fornecedores`, `-multiplos-pacotes`, `-individual-por-liquidacoes`, `-individual-por-liquidacoes-multiplos-pacotes`, `cnab-240-cef-pagto-fornecedores`, `cnab-240-cef-pagto-fornecedores-vanpix`, `cnab-240-itau-pagto-fornecedores`, `cnab-240-itau-pagto-fornecedores-versao-2`: só `busca` em fontes `Dados.*`, `Arquivo.novo` e `Resultado.arquivo` (ex.: `cnab-240-bb-pagto-fornecedores`, linhas 538 e 1267). Nenhum `Http`, `Email`, `Notificacao`, `Scripts.*.executar`, `cria` ou `atualiza` (grep nos 8). O arquivo gerado é a remessa que o técnico ou cliente envia ao banco; o script não envia.
- `2-geracao-arquivo-para-transparencia`: só busca e `Arquivo.novo('extrato.txt', 'txt')` + `arquivoTxt.salvar()` (linhas 31 e 145); devolve o arquivo com `retornar`. Não envia nada. Mas é chamado pelo `#1`, que envia.
- `custom-analisador-de-regularizacoes`: uma busca em `conciliacoesBancariasPendencias` e `imprimir` (linhas 5–71). Nem arquivo gera.

Use todos esses só como referência de código.
