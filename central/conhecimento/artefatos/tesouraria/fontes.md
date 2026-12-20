# Fontes de dados: Tesouraria (curado)

- A lista completa de temas e campos usados pelos exemplos está em `fontes-observadas.md`, gerado por `python ferramentas/catalogo_fontes.py tesouraria`. Gere de novo depois de cada `extrair-base`.
- Este arquivo guarda o que foi **explicado a partir dos exemplos**. Nada aqui foi testado ainda numa demanda: quando uma demanda confirmar um campo, a skill `registrar-aprendizado` marca "confirmado" e cita a demanda.
- Sistema 67 no Studio (`/sistemas/67/`, visto no `origem_url` de todas as fichas).
- O `fontes-observadas.md` junta os campos de um tema com os dos seus sub-recursos e, às vezes, com os de outra fonte guardada na mesma variável (ex.: a seção `pacotesPagamentos` de lá traz campos de `documentosPagamentos.*`). As tabelas abaixo separam por sub-recurso, lendo o código.

## O Tesouraria lê a Contabilidade

**Confirmado nos exemplos:** o Tesouraria quase não tem fonte própria. 51 dos 53 exemplos usam `Dados.contabilidade.v1.*` (413 ocorrências). Os dois que não usam são `relatorio-de-permissoes-tesouraria` (`Dados.suite.autorizacoes.v1`) e `custom-criar-grupos-de-permissoes-tesouraria` (só Http). A única fonte `Dados.tesouraria.v1.*` é `movimentacoes.financeiras`: aparece em 3 relatórios de conciliação e é consultada em 2 (`razao-analitico-da-conciliacao-bancaria`, `situacao-da-conciliacao-bancaria`); em `situacoes-das-conciliacoes-rj` só é declarada (linha 19).

| Ativo | Usos | Exemplos |
|---|---|---|
| `Dados.contabilidade.v1` | 413 | 51 |
| `Dados.dinamico.v2` | 37 | 37 (todos os relatórios) |
| `Dados.suite.licenciamento.v1.entidades` | 13 | 13 (só é consultada nos 8 CNAB; nos 5 relatórios é declarada e não usada) |
| `Dados.tesouraria.v1.movimentacoes.financeiras` | 3 | 3 (consultada em 2) |
| `Dados.suite.autorizacoes.v1.autorizacoes` | 1 | 1 |

## Temas mais usados (53 exemplos: 37 relatórios, 16 scripts)

Como contei: script Python sobre os 53 `*.groovy`. Antes de contar, juntei as formas quebradas em linhas (`Dados.contabilidade` / `.v1` / `.assinatura` em `situacao-da-conciliacao-bancaria` e `situacoes-das-conciliacoes-rj`; `Dados.contabilidade.` / `v1.` / `saldoBancario` em `razao-para-conciliacao-bancaria-rj`). "Usos" = ocorrências de `Dados.contabilidade.v1.<tema>` no código, contando declarações de variável que nunca são consultadas; "Exemplos" = em quantos aparece; R/S = relatórios/scripts.

| Tema | Usos | Exemplos (R/S) | Para que serve |
|---|---|---|---|
| `documentosPagamentos` (com sub-recursos) | 60 | 18 (8/10) | itens de um pacote de pagamento (borderô, ordem bancária) |
| `.documentosPagamentos.empenhos` | 17 | 17 (7/10) | pagamento de empenho dentro do pacote |
| `.documentosPagamentos.despesasExtras` | 17 | 17 (7/10) | pagamento de despesa extra dentro do pacote |
| `.documentosPagamentos.subempenhos` | 13 | 13 (5/8) | pagamento de subempenho dentro do pacote |
| `.documentosPagamentos.devolucoesReceitas` | 13 | 13 (5/8) | devolução de receita dentro do pacote |
| `anulacoes` (com sub-recursos) | 36 | 19 (11/8) | anulações de pagamento, despesa extra, liquidação, arrecadação |
| `.anulacoes.pagamentosEmpenhos` | 12 | 12 (4/8) | anulação de pagamento de empenho (CNAB e notas) |
| `.anulacoes.documentosPagamentos.despesasExtras` | 9 | 9 (1/8) | anulação de documento de despesa extra no pacote |
| `credores` | 32 | 8 (0/8) | natureza jurídica do credor (só CNAB) |
| `pagamentosVinculosLiquidacoes` | 29 | 22 (14/8) | pagamento × liquidação (valor pago de cada liquidação). Nos 8 CNAB só é declarada |
| `assinatura` | 25 | 18 (18/0) | assinantes por grupo |
| `enderecos` | 22 | 20 (10/10) | endereço do credor |
| `contasBancariasEntidades` | 20 | 19 (7/12) | conta bancária da entidade |
| `pacotesPagamentos` | 16 | 16 (6/10) | pacote de pagamento (lote) |
| `recursos` (com sub-recursos) | 16 | 9 (9/0) | valores por recurso (pagamento, despesa extra, arrecadação, retenção) |
| `vencimentos` | 15 | 15 (7/8) | vencimento da liquidação. Só é consultada nas 2 ordens cronológicas; nos outros 13 é declarada e não usada |
| `retencoes` (com sub-recursos) | 15 | 10 (10/0) | retenções da liquidação, do pagamento, da despesa extra |
| `loa` | 9 | 9 (9/0) | traduz o id do exercício (parâmetro) para o ano |
| `saldoBancario` (com `.tipoAplicacao`, `.recurso`) | 8 | 5 (4/1) | saldo anterior, entradas, saídas e saldo atual por conta |
| `configuracoes.remessasBancarias` | 8 | 8 (0/8) | declarada nos 8 CNAB e nunca consultada |
| `conciliacoesBancariasPendencias` | 8 | 8 (7/1) | pendências (débitos e créditos) da conciliação |
| `conciliacoesBancarias` | 8 | 8 (8/0) | conciliação bancária do mês |
| `subempenhos` | 7 | 4 (4/0) | subempenho (organograma, exercício do empenho) |
| `transferencias` | 6 | 5 (5/0) | transferência bancária entre contas |
| `contasBancarias` (`.vigencias`, `.vigenciasTipoAplicacao`) | 6 | 5 (5/0) | vigência da conta e do tipo de aplicação |
| `empenhos` | 6 | 6 (4/2) | filtro de organograma e natureza do empenho |
| `responsaveis` | 6 | 6 (6/0) | tesoureiro e contador (relatórios TCE-RJ) |
| `origensClassificacoesDespesasExtras`, `receitasDevolucoes` | 4 / 4 | 4 / 4 | origem da despesa extra (liquidação/pagamento); receita da devolução |
| `Dados.tesouraria.v1.movimentacoes.financeiras` | 3 | 3 (3/0) | movimento financeiro por conta (razão, situação da conciliação) |
| `transparencia`, `parametroTransparencia` | 3 / 2 | 3 / 2 (só scripts) | envio de extrato ao Transparência Fly |
| Outros com 1 a 3 usos | — | — | `contasBancariasCredores`, `movimentacaoContabilEmpenho`, `classificacoesDespesasExtras`, `parametrosOrcamentarios`, `organogramas`, `contaBancariaEntidadeExercicioOrganograma`, `liquidacoesEmpenhos`, `receitas.*`, `fonteAdicionalSequencialRemessaBancaria`, `entidades`, `despesasExtras`, `comprovantes.despesasExtras`, `telefones`, `itensEquivalenciasInformados`, `vinculoContaContabil`, `contaBancariaAdministracaoRecurso` |

Exemplos repetidos: 5 pares têm código **idêntico** (diff sem diferença): `cnab-240-bb-pagto-fornecedores` = `-multiplos-pacotes`; `cnab-240-bb-pagto-fornecedores-individual-por-liquidacoes` = `-multiplos-pacotes`; `obn600-bb-pagto-fornecedores` = `-multiplos-pacotes`; `nota-da-ordem-de-pagamento-com-numero-das-liquidacoes` = `-1`; `relacao-de-ordem-bancaria` = `relatorio-de-ordens-bancarias-pmr`. As contagens acima contam cada cópia.

## Modelo do pagamento: pacote, documento e pagamento contábil

Três níveis aparecem nos exemplos:
1. **Pacote** (`pacotesPagamentos`): o lote enviado ao banco. Tem `numero`, `data`, `descricao`, `exercicio.ano`, `entidade`, `contaBancariaEntidade` e `transacaoFinanceiraExercicio.transacaoFinanceira.tipo` (`'ORDEM_BANCARIA'` em `relatorio-de-ordens-bancarias-rj`, linha 233).
2. **Documento do pacote** (`documentosPagamentos.empenhos`/`.subempenhos`/`.despesasExtras`/`.devolucoesReceitas`): cada pagamento dentro do pacote, com a conta do credor.
3. **Pagamento contábil** (`pagamentosVinculosLiquidacoes`, `recursos.pagamentos`, `anulacoes.pagamentosEmpenhos`): o pagamento visto pela Contabilidade.

A ponte entre 2 e 3 é `documentoPagamento.identificadorContabil`: é o `pagamento.id` da Contabilidade (`nota-de-pagamento-da-tesouraria-rj`, linhas 143 e 188; `cnab-240-bb-pagto-fornecedores`, linha 584). Para despesa extra, é o id da despesa extra (`nota-de-pagamento-de-despesa-extra-rj`, linha 391).

## Dados.contabilidade.v1.pacotesPagamentos

| Campo | Significado | Visto em |
|---|---|---|
| `id` | id do pacote; é o que o sistema manda no parâmetro `id`/`pacotesIds` | cnab-240-bb-pagto-fornecedores, relacao-de-pagamento-do-tesouraria |
| `numero`, `data`, `descricao` | número, data e descrição do pacote | relacao-de-pagamento-do-tesouraria, relatorio-de-ordens-bancarias-rj |
| `exercicio.ano`, `entidade(id, cnpj, nome)` | exercício e entidade; servem de cabeçalho | nota-de-pagamento-da-tesouraria-rj, relacao-de-pagamento-do-tesouraria |
| `contaBancariaEntidade(id, descricao, conta(numero, digito, tipo, banco(nome, numeroBanco), agencia(numeroAgencia, digitoAgencia, nome)))` | conta da entidade que paga | relacao-de-pagamento-do-tesouraria |
| `transacaoFinanceiraExercicio.transacaoFinanceira.tipo` | tipo da transação; filtro `= 'ORDEM_BANCARIA'` | relatorio-de-ordens-bancarias-rj, cnab-240-cef-pagto-fornecedores |

O último pacote do exercício sai com `busca(ordenacao: "numero desc", criterio: "exercicio.ano = $exercicio", campos: "numero", parametros: [limit:1])` (`obn600-bb-pagto-fornecedores`, linha 105).

## Dados.contabilidade.v1.documentosPagamentos.*

Os quatro sub-recursos têm a mesma forma. Filtro sempre por `pacote.id in (...)`.

| Campo | Significado | Visto em |
|---|---|---|
| `pacote(id, numero, descricao, data, exercicio.ano, entidade(id, nome))` | pacote do documento | relacao-de-pagamento-do-tesouraria, obn-350-arquivo-retorno-de-remessa |
| `documentoPagamento(id, valor, valorBaixa, codigoBarras, numeroCadastro.numero, exercicio.ano)` | o documento. `valorBaixa` é o valor que vai para a remessa (`cnab-240-bb-pagto-fornecedores`, linha 572, `@TES-10525`) | cnab-240-bb-pagto-fornecedores, relacao-de-pagamento-do-tesouraria |
| `documentoPagamento.identificadorContabil` | id do pagamento (ou da despesa extra) na Contabilidade | nota-de-pagamento-da-tesouraria-rj, cnab-240-bb-pagto-fornecedores |
| `documentoPagamento.documento(numero, tipoDocumento, idOrigem, numeroSubdocumento, data, exercicio.ano)` | documento de origem. `tipoDocumento`: `EMPENHO`, `SUBEMPENHO`, `DESPESA_EXTRA`, `DEVOLUCAO_RECEITA`; `idOrigem` é o id do empenho, subempenho, despesa extra ou devolução (`relacao-de-pagamento-do-tesouraria`, linhas 927–969, busca `empenhos`/`subempenhos` por `id in`, `classificacoesDespesasExtras` por `despesaExtra.id in` e `receitasDevolucoes` por `devolucao.id in`) | relacao-de-pagamento-do-tesouraria, relatorio-de-ordens-bancarias-rj |
| `documentoPagamento.documento.credor(id, nome, tipo, credorFisica.pessoaFisica.cpf, credorJuridica.pessoaJuridica.cnpj)` | credor | cnab-240-bb-pagto-fornecedores, relacao-de-pagamento-do-tesouraria |
| `contaBancariaCredor(credor.id, conta(numero, digito, tipo, banco(numeroBanco, nome), agencia(numeroAgencia, digitoAgencia, nome)))` | conta do credor (destino do crédito) | cnab-240-bb-pagto-fornecedores, relacao-de-pagamento-do-tesouraria |
| `contaBancariaEntidade(id, conta(...))` | conta da entidade | obn600-bb-pagto-fornecedores, relacao-de-pagamento-do-tesouraria |

Anulações no pacote: `anulacoes.documentosPagamentos.despesasExtras` (`documentoPagamentoDespesaExtra(id, pacote.id)`), `.empenhos` e `.subempenhos` (`relacao-de-pagamento-do-tesouraria`, linhas 114–116). Anulação de pagamento de empenho: `anulacoes.pagamentosEmpenhos` com `pagamento.id`, `anulacao(valor, data)` e `valorAnulacaoBaixa` (o comentário `@TES-20813` em `cnab-240-bb-pagto-fornecedores`, linha 585, diz que é o campo certo para o valor anulado da baixa).

## Pagamentos por documento: confirmado em demanda

**Confirmado em `2026-11-29-itatiaia-pagamentos-por-documento`** (execução "Concluído" e totais conferidos). Detalhes em `licoes/2026-11-29-campos-do-pagamento-de-empenho.md`.

| Tema | Campos e filtros usados |
|---|---|
| `pagamentosEmpenhos` | `id, data, valorTotalPagamento, numeroCadastro(numero), exercicio(ano), baixa(numeroDocumento), subempenho(numero), empenho(numeroCadastro(numero), exercicio(ano), credor(nome), diaria(credor(nome)), precatorio(credor(nome)), divida(credor(nome)))`; filtro `data`, `entidade.id`, `id in`. **Não existe `valor`.** A baixa não tem data. |
| `despesasExtras` | `id, valor, numeroCadastro(numero), exercicio(ano), credor(nome), baixa(data, numeroDocumento)`; filtro `baixa.data`, `entidade.id`, `id in` |
| `recursos.pagamentos` / `recursos.despesasExtras` | `recursoVinculo(recurso(numero, descricao))`; filtro `pagamento.id in` / `despesaExtra.id in` |
| `comprovantesLiquidacoes` / `comprovantes.despesasExtras` | `comprovanteVinculo(comprovante(numero, serie, tipo(descricao)))`; filtro `liquidacao.id in` / `despesaExtra.id in` |
| `anulacoes.pagamentosEmpenhos` / `anulacoes.despesasExtras` | `anulacao(valor, data)`, `pagamento(id)` / `despesaExtra(id)`; filtro `anulacao.data`, `anulacao.entidade.id`. Anulação de despesa extra sem baixa é cancelamento: ver `licoes/2026-11-29-anulacao-de-despesa-extra-sem-baixa.md` |
| `classificacoesDespesasExtras` | `valor, despesaExtra(id)`; filtro `despesaExtra.baixa.data` (rota de conferência: soma = `despesasExtras.valor`) |
| `anulacoes.vinculosPagamentosLiquidacoes` | `anulacaoPagamento(id, anulacao(valor), pagamento(id))`; filtro `anulacaoPagamento.anulacao.data` (rota de conferência) |

## Dados.contabilidade.v1.pagamentosVinculosLiquidacoes

Uma linha por par pagamento × liquidação. Um pagamento com duas liquidações volta duas vezes (comentário em `nota-da-ordem-de-pagamento-com-numero-das-liquidacoes`, linhas 7–12).

| Campo | Significado | Visto em |
|---|---|---|
| `valor` | valor pago daquela liquidação | nota-de-pagamento-de-empenho-rj, razao-para-conciliacao-bancaria-rj |
| `pagamento(id, data, valorTotalPagamento, numeroCadastro.numero, exercicio.ano, entidade(id, nome))` | o pagamento (ordem de pagamento) | nota-de-pagamento-da-tesouraria-rj, relacao-de-pagamentos-da-tesouraria-rj |
| `pagamento.baixa(numeroDocumento, valor, contaBancariaEntidade(...), contaBancariaCredor(...), transacaoFinanceiraExercicio.transacaoFinanceira.descricao)` | baixa: conta que pagou, conta do credor, documento bancário | nota-de-pagamento-da-tesouraria-rj, razao-para-conciliacao-bancaria-rj |
| `pagamento.empenho(numeroCadastro.numero, data, especificacao, credor(...), recursoVinculo.recurso(numero, descricao), despesa(organograma, funcao, subfuncao, programa, acao, natureza))` | empenho pago | nota-de-pagamento-da-tesouraria-rj, nota-da-ordem-de-pagamento-rj |
| `liquidacao(id, data, valor, especificacao, numeroCadastro.numero, exercicio.ano)` | liquidação paga | nota-de-pagamento-de-empenho-rj, nota-da-ordem-de-pagamento-rj |
| `liquidacao.camposAdicionais.padrao(processo_desp, ano_processo_desp)`, `liquidacao.empenho.camposAdicionais.padrao(...)` | processo administrativo gravado como campo adicional (varia por cliente) | nota-de-pagamento-de-empenho-rj, relatorio-de-ordens-bancarias-rj |
| `entidade.id` | entidade; filtro `entidade.id = X` | razao-para-conciliacao-bancaria-rj, relacao-de-pagamentos-da-tesouraria-rj |

Filtros vistos: `pagamento.id in (...)`, `pagamento.data >= X and pagamento.data <= Y`, `pagamento.exercicio.ano`, `pagamento.numeroCadastro.numero`, `liquidacao.id`, `liquidacao.empenho.exercicio.ano < $exercicio` (restos a pagar, `relacao-de-pagamentos-da-tesouraria-rj`, linha 270).

Anulação: `anulacoes.vinculosPagamentosLiquidacoes` com `anulacaoPagamento(anulacao(data, valor, motivo, exercicio.ano), numeroCadastro.numero, valorTotalRetencao, pagamento.baixa(...))` e `pagamentoLiquidacao(pagamento(...), liquidacao(...))`. Visto em: relacao-de-anulacao-de-pagamento-da-tesouraria-rj, razao-para-conciliacao-bancaria-rj.

## Credor do empenho: quatro caminhos

O credor do empenho pode estar em `empenho.credor`, `empenho.diaria.credor`, `empenho.precatorio.credor` ou `empenho.divida.credor`. `nota-de-pagamento-de-empenho-rj` escolhe pelo `empenho.identificador` (linhas 233–259): `FOLHA`, `CREDOR`, `CONVENIO`, `ADIANTAMENTO`, `PROCESSO`, `CONTRATO` → `credor`; `DIARIA` → `diaria.credor`; `PRECATORIO` → `precatorio.credor`; `DIVIDA` → `divida.credor`. `nota-da-ordem-de-pagamento-rj` também pede `pagamento.empenho.diaria.credor(...)` (linhas 223–225).

Endereço e telefone: `Dados.contabilidade.v1.enderecos` (`logradouro(nome, cep)`, `numero`, `complemento`, `bairro.nome`, `cep`, `municipio(nome, uf, estado.nome)`, `credor.id`) e `Dados.contabilidade.v1.telefones` (`numero`, `tipo`, `credor.id`; critério `principal = true`). Filtro `credor.id = X` (`nota-da-ordem-de-pagamento-rj`, linha 533; `cnab-240-bb-pagto-fornecedores`, linha 292). Contas do credor: `Dados.contabilidade.v1.contasBancariasCredores` (`padrao`, `conta(numero, digito, dataAbertura, dataFechamento, banco(...), agencia(...))`), filtro `credor.id = X and (conta.dataFechamento is null or conta.dataFechamento >= <data>)` (`nota-da-ordem-de-pagamento-rj`, linha 554).

Natureza jurídica (só CNAB): `Dados.contabilidade.v1.credores` com o caminho `credorJuridica.credor.credorJuridica.credor.credorJuridica.credor.credorJuridica.credor.credorJuridica.pessoaJuridica.natureza(numero, descricao)` (`cnab-240-bb-pagto-fornecedores`, linha 609). O caminho repetido é estranho; não confirmado se a forma curta `credorJuridica.pessoaJuridica.natureza` funciona.

## Despesa extra

| Fonte | Campos | Visto em |
|---|---|---|
| `despesasExtras` | `id`, `numeroCadastro.numero`, `data`, `valor`, `especificacao`, `paga`, `exercicio.ano`, `entidade(id, nome)`, `credor(id, nome, tipo)`, `baixa(data, numeroDocumento, contaBancariaEntidade(...))`, `camposAdicionais.padrao(processo_desp, ano_processo_desp)`; filtro `id in (...)` ou `exercicio.ano = X and entidade.id = Y and numeroCadastro.numero in (...)` | nota-de-pagamento-de-despesa-extra-rj |
| `classificacoesDespesasExtras` | `id`, `valor`, `despesaExtra(...)`, `receitaExtra.descricao`, `retencao.descricao`, `organogramaOrigem(numero, organogramaPai.numero)`; filtro `despesaExtra.id`, `despesaExtra.baixa.data` | nota-de-pagamento-de-despesa-extra-rj, razao-para-conciliacao-bancaria-rj, relacao-de-pagamento-do-tesouraria |
| `recursos.classificacoesDespesasExtras` | `classificacaoDespesaExtra.despesaExtra(...)`, `recursoVinculo(recurso(numero, descricao), valor)`; filtro `classificacaoDespesaExtra.despesaExtra.baixa.data` | nota-de-pagamento-da-tesouraria-rj, relacao-de-pagamentos-da-tesouraria-rj |
| `origensClassificacoesDespesasExtras` | `liquidacaoOrigem(numeroCadastro.numero, data, exercicio.ano, empenho(...))`, `pagamentoOrigem.empenho...`, `despesaExtraOrigem.numeroCadastro.numero`, `recursoVinculo.valor`; filtro `classificacaoDespesaExtra.id` ou `classificacaoDespesaExtra.despesaExtra.id` | nota-de-pagamento-de-despesa-extra-rj, relatorio-de-ordens-bancarias-rj |
| `anulacoes.despesasExtras` | `anulacao(data, valor)`, `despesaExtra(...)`; filtro `despesaExtra.id` ou `anulacao.data` | nota-de-pagamento-de-despesa-extra-rj, razao-para-conciliacao-bancaria-rj, relacao-de-anulacao-de-pagamento-da-tesouraria-rj |
| `retencoes.despesasExtras`, `comprovantes.despesasExtras`, `recursos.despesasExtras` | retenções, comprovantes (`comprovanteVinculo(valor, comprovante(numero, data, tipo.descricao))`) e recursos da despesa extra; filtro `despesaExtra.id` | nota-de-pagamento-de-despesa-extra-rj |

## Retenções

| Fonte | Campos | Visto em |
|---|---|---|
| `retencoes.liquidacoes` | `retencaoVinculo(id, valor, credor.nome, retencaoExercicio(exercicio.ano, retencao(id, descricao, tipo), receita(id, natureza(numero, descricao), organograma.numero)))`, `liquidacao(...)`; filtro `liquidacao.id = X` ou por `liquidacao.data` | nota-de-pagamento-de-empenho-rj, relacao-de-arrecadacoes-rj, relacao-de-pagamentos-da-tesouraria-rj |
| `retencoes.pagamentos` | `pagamento(id, valorTotalRetencao)`, `retencaoVinculo(...)`; filtro `pagamento.id = X` | nota-da-ordem-de-pagamento-rj |
| `retencoes.anulacoes.liquidacoes` | `anulacao(anulacao(data, valor, motivo), liquidacao(...))`, `retencaoVinculo(...)` | relacao-de-anulacao-de-pagamento-da-tesouraria-rj, relatorio-de-ordem-cronologica-de-empenhos-a-pagar-descontinuado |
| `recursos.retencoesVinculos` | recurso da retenção; filtro `retencaoVinculo.id = X` | relacao-de-arrecadacoes-rj, relacao-de-pagamentos-da-tesouraria-rj |

`relacao-de-arrecadacoes-rj` trata a retenção como arrecadação (receita da retenção, linha 105–116).

## Arrecadações e anulações de arrecadação

| Fonte | Campos | Visto em |
|---|---|---|
| `recursos.receitas.arrecadacoes` | `receitaArrecadacao(id, valor, totalDeducoes, arrecadacao(id, data, numeroDocumento, especificacao, situacao, tipoClassificacao, valor, contaBancariaEntidade(...), transacaoFinanceiraExercicio...), receitaOrcamentaria(id, natureza))`, `recursoVinculo(recurso(...), entidade(...))`; filtro `exercicio.ano`, `receitaArrecadacao.arrecadacao.data` | relacao-de-arrecadacoes-rj |
| `recursos.receitas.arrecadacoesExtrasOrcamentarias` | igual, com `receitaArrecadacao.receitaExtraExercicio.receitaExtra(id, descricao)` | relacao-de-arrecadacoes-rj |
| `recursos.receitas.anulacoes.arrecadacoes` / `.arrecadacaosExtrasOrcamentarias` | `receitaAnulacaoArrecadacao(valor, anulacaoArrecadacao.anulacao(data, valor, motivo), receitaArrecadacao(...))`. Atenção à grafia `arrecadacaosExtrasOrcamentarias` | relacao-de-anulacao-de-arrecadacoes-rj, relacao-de-arrecadacoes-rj |
| `recurso.deducao.arrecadacaoOrcamentaria` (singular) | dedução da receita; filtro `deducaoArrecadacao.receitaArrecadacao.arrecadacao.data` | relacao-de-arrecadacoes-rj |
| `receitas.arrecadacoesOrcamentarias`, `receitas.arrecadacoesExtraorcamentarias`, `receitas.anulacoes.ArrecadacoesOrcamentarias`, `anulacoes.arrecadacoesExtraorcamentarias` | arrecadações por conta para o razão; filtro `arrecadacao.situacao != 'EM_ELABORACAO'` | razao-para-conciliacao-bancaria-rj |
| `arrecadacoesOrcamentarias`, `anulacoes.arrecadacoesOrcamentarias`, `devolucoesReceitas`, `pagamentosEmpenhos` | complemento do movimento financeiro por id (`id in (...)`) | razao-analitico-da-conciliacao-bancaria |

`receitas.anulacoes.ArrecadacoesOrcamentarias` está com "A" maiúsculo em `razao-para-conciliacao-bancaria-rj` (linha 420). Não confirmado se o nome é indiferente a maiúsculas; use a grafia minúscula ao escrever código novo e teste.

## Contas bancárias da entidade

| Fonte | Campos | Visto em |
|---|---|---|
| `contasBancariasEntidades` | `id`, `descricao`, `contaCorrente`, `classificacao.descricao`, `entidade(id, nome, cnpj)`, `conta(id, numero, digito, situacao, dataFechamento, banco(nome, numeroBanco), agencia(numeroAgencia, digitoAgencia))`; filtro `entidade.id`, `id`, `conta.situacao = 'ABERTA'` | situacao-da-conciliacao-bancaria, situacoes-das-conciliacoes-rj, saldo-das-contas-bancarias |
| `contasBancariasEntidades.camposAdicionais.padrao` | `convenio`, `codCompromisso`, `paramTransmissao` (CNAB BB), `contratoObn600`, `ugObn600` (OBN600). Configuração bancária do cliente gravada como campo adicional | cnab-240-bb-pagto-fornecedores, obn600-bb-pagto-fornecedores |
| `contasBancarias.vigencias` | `contaBancariaEntidade.id`, `dataInicial`, `dataFinal`, `entidade.id`. Conta ativa = `dataFinal is null` no critério; no valor lido, vazio vem como 1800-01-01 | relacao-de-conta-bancaria, situacoes-das-conciliacoes-rj, razao-analitico-da-conciliacao-bancaria |
| `contasBancarias.vigenciasTipoAplicacao` | igual, mais `tipoAplicacao(id, descricao)` | situacoes-das-conciliacoes-rj, tce-rj-deliberacao-277-modelo-21-conciliacao-bancaria |
| `contasBancariasRecursosAdministrados`, `contaBancariaRecursoMovimentado` | `contaBancariaRecurso(recurso(id, numero, descricao), contaBancariaEntidadeExercicio(contaBancariaEntidade.id, exercicio.ano))` | relacao-de-conta-bancaria |
| `contaBancariaAdministracaoRecurso` | `padrao`, `contaBancariaEntidade(id, contaCorrente, contaPoupanca)`, `administracaoRecurso(exercicio.ano, recurso(numero, descricao))` | tce-rj-deliberacao-277-modelo-21-conciliacao-bancaria |
| `contaBancariaEntidadeExercicioOrganograma` | `contaBancariaExercicio.contaBancariaEntidade.id`, `organograma(id, numero)`; conta por organograma | relatorio-de-ordens-bancarias-rj |
| `contasBancariasEntidadeExercicio`, `vinculoContaContabil`, `itensEquivalenciasInformados` | classificação e conta contábil da conta bancária; equivalência TCE (`equivalencia.configuracaoEquivalencia.descricao = 'Contas bancárias (correntes)'`) | tce-rj-deliberacao-277-modelo-21-conciliacao-bancaria |

## Dados.contabilidade.v1.saldoBancario

Fonte com **parâmetros obrigatórios de período**: `busca(criterio: ..., campos: ..., parametros: [dataInicial: 'yyyy-MM-dd', dataFinal: 'yyyy-MM-dd'])`. O critério usa `entidadeId` (não `entidade.id`) e `contaBancariaEntidade.id`.

| Campo | Significado | Visto em |
|---|---|---|
| `saldoAnterior`, `saldoEntrada`, `saldoSaida`, `saldoAtual` | saldo no início do período, entradas, saídas e saldo no fim | demonstrativo-das-contas-banco-tc-02, saldo-das-contas-bancarias |
| `saldoAnteriorCorrente`, `saldoAnteriorAplicacao`, `saldoAtualCorrente`, `saldoAtualAplicacao` | os mesmos saldos separados por conta corrente e aplicação | razao-analitico-da-conciliacao-bancaria, 2-geracao-arquivo-para-transparencia |
| `contaBancariaEntidade(id, descricao, conta(...))`, `entidade(id, nome)`, `data(day, month, year)` | conta, entidade, data do saldo | demonstrativo-das-contas-banco-tc-02, razao-analitico-da-conciliacao-bancaria |

Sub-recursos: `.tipoAplicacao` (mais `tipoAplicacao.descricao`; critério `tipoAplicacaoId in (...)`), `.recurso` (critério `recurso.numero in ('...')` com aspas, `recurso.superavitFinanceiro = true/false`), `.tipoAplicacao.recurso`. Visto em: razao-analitico-da-conciliacao-bancaria (linhas 174–292), saldo-das-contas-bancarias.

## Conciliação bancária

| Fonte | Campos | Visto em |
|---|---|---|
| `conciliacoesBancarias` | `id`, `entidade(id, nome)`, `exercicio.ano`, `dataInicial`, `dataFinal`, `dataFechamento`, `tipoConta` (`'CORRENTE'`/`'POUPANCA'`), `tipoAplicacaoExercicio.tipoAplicacao(id, descricao)`, `contaBancariaEntidade(...)` | situacao-da-conciliacao-bancaria, situacoes-das-conciliacoes-rj, tce-rj-deliberacao-277-modelo-21-conciliacao-bancaria |
| `conciliacoesBancariasPendencias` | `id`, `data`, `valor`, `dataRegularizacao`, `motivo`, `tipoConta`, `entidade(id, nome)`, `tipoMovimentoOrigem`, `tipoMovimentacao.tipoMovimentacaoConciliacaoBancaria(tipo, descricao)`, `conciliacaoBancaria(id, dataInicial, dataFinal, dataFechamento, tipoConta, contaBancariaEntidade(...), tipoAplicacaoExercicio...)` | tce-rj-deliberacao-277-modelo-21-conciliacao-bancaria, custom-busca-por-pendencias-manuais-de-conciliacao, custom-analisador-de-regularizacoes |

- Conciliação **em elaboração** = `dataFechamento` igual a 1800-01-01 (`situacao-da-conciliacao-bancaria`, linhas 106 e 136; `situacoes-das-conciliacoes-rj`, linha 125).
- Tipos de pendência (`tipoMovimentacao.tipoMovimentacaoConciliacaoBancaria.tipo`): `ENTRADA_NAO_CONSIDERADA_BANCO` e `SAIDA_NAO_CONSIDERADA_CONTABILIDADE` somam como **débitos**; `ENTRADA_NAO_CONSIDERADA_CONTABILIDADE` e `SAIDA_NAO_CONSIDERADA_BANCO` como **créditos** (`tce-rj-deliberacao-277-modelo-21-conciliacao-bancaria`, linhas 116 e 132).
- Pendência **manual** = `tipoMovimentoOrigem is null` (`custom-busca-por-pendencias-manuais-de-conciliacao`, linha 20; a leitura vem do nome do relatório, não confirmado na documentação).
- Conciliação sem tipo de aplicação (conta corrente) = `tipoAplicacaoExercicio.tipoAplicacao.id is null` (`situacoes-das-conciliacoes-rj`, linha 118).

## Dados.tesouraria.v1.movimentacoes.financeiras

Movimento financeiro de cada conta (a fonte do razão da conciliação).

| Campo | Significado | Visto em |
|---|---|---|
| `data`, `valor`, `fator` | data, valor e sinal; `fator == 'NEGATIVO'` é saída, o resto é entrada | razao-analitico-da-conciliacao-bancaria (linhas 500–509) |
| `tipoRegistro` (`.key`, `.value`), `idRegistro` | tipo do lançamento e id do registro de origem. `.value` curto (`ARR_ORC`, `ANL_ARR_ORC`, `DEV_REC`, `PAG`); `.key` longo (`ARRECADACAO_ORCAMENTARIA`, `ANULACAO_ARRECADACAO_EXTRA`...) | razao-analitico-da-conciliacao-bancaria (linhas 421–424, 470) |
| `tipoRegistroDetalhado` | só no critério; os relatórios excluem ajustes de recurso, depósito/saque em dinheiro e lançamentos de retenção | razao-analitico-da-conciliacao-bancaria (linhas 376–382), situacao-da-conciliacao-bancaria (linhas 145–147) |
| `tipoConta` | `CORRENTE` ou aplicação | razao-analitico-da-conciliacao-bancaria (linha 478) |
| `contaBancariaEntidade(id, descricao, conta(...))`, `tipoAplicacaoExercicio.tipoAplicacao(id, descricao)` | conta e tipo de aplicação | razao-analitico-da-conciliacao-bancaria |
| `transacaoFinanceiraExercicio.transacaoFinanceira(id, tipo, descricao)`, `recurso(id, numero, descricao, superavitFinanceiro)`, `credor(id, nome)`, `historico`, `numeroPacote`, `numeroDocumento`, `entidade.id` | detalhes do lançamento | razao-analitico-da-conciliacao-bancaria |

Filtros: `entidade.id`, `data >= X and data <= Y`, `contaBancariaEntidade.id > 0` (descarta movimento sem conta), `contaBancariaEntidade.id in (...)`, `recurso.numero in ('...')`.

`razao-para-conciliacao-bancaria-rj` não usa esta fonte: monta o razão juntando pagamentos, anulações, despesas extras, arrecadações e transferências da Contabilidade (linhas 83–628).

## Dados.contabilidade.v1.transferencias

| Campo | Significado | Visto em |
|---|---|---|
| `id`, `numeroCadastro.numero`, `exercicio.ano`, `entidade(id, nome, cnpj)` | transferência | nota-de-transferencia-bancaria, relatorio-de-transferencia-bancaria |
| `data`, `dataVencimento`, `baixa(data, numeroDocumento)` | data do lançamento e da baixa. Nota: data da baixa quando o ano não é 1800, senão `data` (`nota-de-transferencia-bancaria`, linha 123) | nota-de-transferencia-bancaria, relacao-de-transferencia-bancaria |
| `valor`, `finalidade`, `situacao` | valor, finalidade, situação | relatorio-de-transferencia-bancaria, relacao-de-transferencia-bancaria |
| `contaBancariaOrigem(...)`, `contaBancariaDestino(...)`, `tipoContaOrigem`, `tipoContaDestino` | contas; tipo começa com `P` (poupança/aplicação) ou `C` | relatorio-de-transferencia-bancaria (linhas 130–131), nota-de-transferencia-rj |
| `tipoAplicacaoExercicioOrigem.tipoAplicacao.descricao`, `tipoAplicacaoExercicioDestino...` | tipo de aplicação; vazio = corrente | nota-de-transferencia-bancaria (linhas 100–114) |
| `recurso(id, numero, descricao)` | recurso | nota-de-transferencia-rj, relacao-de-transferencia-bancaria |

Filtros: `baixa.data` (notas e razão RJ) ou `data` (relações); `contaBancariaOrigem.id`, `contaBancariaDestino.id`, `(contaBancariaDestino.id in (...) or contaBancariaOrigem.id in (...))` (`relacao-de-transferencia-bancaria`, linha 113).

## Ordem cronológica de pagamentos

Só aparece em dois relatórios marcados `[DESCONTINUADO]` (`iemr-ordem-cronologica-de-empenhos-a-pagar-descontinuado`, `relatorio-de-ordem-cronologica-de-empenhos-a-pagar-descontinuado`):
- `liquidacoesEmpenhos`: `id`, `data`, `valor`, `numeroCadastro.numero`, `exercicio.ano`, `entidade.id`, `empenho(id, numero, credor.nome, recursoVinculo.recurso, despesa.natureza.numero)`, campos adicionais `categoria`, `just_Ordem`, `status_pg`, `processo_desp`, `processo_pgto_SEI` e, no empenho, `cat_Ordem`. Os nomes dos campos adicionais são do cliente.
- `vencimentos`: `liquidacao.numeroCadastro.numero`, `vencimento(data, entidade.id)`; filtro `liquidacao.data`.
- `anulacoes.liquidacoesEmpenhos`, `retencoes.liquidacoes`, `retencoes.anulacoes.liquidacoes`, `pagamentosVinculosLiquidacoes`, `anulacoes.pagamentosEmpenhos` por `liquidacao.id` / `pagamento.id`.

## Assinantes e responsáveis

- `Dados.contabilidade.v1.assinatura` (18 relatórios): `grupoConfiguracaoAssinatura(id, descricao)`, `assinante(id, nome, cpfFormatado, funcao, complemento)`, `entidade.id`; ordenação `assinante.ordem asc`. As três formas de filtro estão em `padroes.md`.
- `Dados.contabilidade.v1.responsaveis` (6 relatórios TCE-RJ): `nome`, `registro` (CRC do contador), `camposAdicionais.padrao.matricula`; filtro `id = $tesoureiro` / `id = $contador` (`tce-rj-deliberacao-277-modelo-21-conciliacao-bancaria`, linhas 78–89).

## Outras fontes de apoio

| Fonte | Para que | Visto em |
|---|---|---|
| `loa` | parâmetro "exercício" é o id da LOA: `loa.busca(criterio: "id = $exercicio", campos: "exercicio.ano", primeiro:true).exercicio?.ano` | nota-de-pagamento-de-empenho-rj (linha 82), tce-rj-deliberacao-277-modelo-21-conciliacao-bancaria (linha 43) e mais 7 |
| `parametrosOrcamentarios` | `utilizaOrdemBaixa`, `estagioEfetivacaoRetencao` do exercício | relatorio-de-ordens-bancarias-rj (linha 5) |
| `organogramas` | `id`, `numero`, `configuracao.id`; filtro de organograma por número | relatorio-de-ordens-bancarias-rj (linha 171) |
| `empenhos`, `subempenhos`, `receitasDevolucoes` | conferir se o documento do pacote é do organograma pedido (`id = idOrigem`) | relatorio-de-ordens-bancarias-rj (linhas 466, 651, 968) |
| `movimentacaoContabilEmpenho` | valores pagos/retidos/anulados de restos a pagar por empenho até uma data (`dataMovimentacao <= X`) | nota-da-ordem-de-pagamento-rj (linhas 588–604) |
| `recursos.pagamentos` | recurso e valor de cada pagamento (`recursoVinculo(recurso(numero, descricao), valor)`) | nota-de-pagamento-de-empenho-rj (linha 150), nota-da-ordem-de-pagamento-rj (linha 573) |
| `entidades` | ids de todas as entidades (consolidado) | demonstrativo-das-contas-banco-tc-02 (linha 40) |
| `Dados.suite.licenciamento.v1.entidades` | endereço da entidade para o header do CNAB (`endereco`, `numero`, `complemento`, `municipio(nome, estado.uf)`, `cep`) | cnab-240-bb-pagto-fornecedores (linhas 251–253) |
| `Dados.suite.autorizacoes.v1.autorizacoes` | usuários, grupos e permissões | relatorio-de-permissoes-tesouraria |
| `fonteAdicionalSequencialRemessaBancaria` | fonte adicional com o sequencial do arquivo OBN; `parametros: ["exercicio": X]`. É escrita por POST (ver `padroes.md`, scripts que gravam) | obn600-bb-pagto-fornecedores (linhas 112–122) |
| `transparencia.dadosExtratosBancarios`, `parametroTransparencia`, `movimentacoes.bancarias` | dados e parâmetros do envio ao Transparência Fly (`chaveAcesso`, `emailRetorno`, `entidade.cnpj`) | 1-enviar-dados-para-o-transparencia-fly, 2-geracao-arquivo-para-transparencia |
