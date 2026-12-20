# Fontes de dados: Contábil (curado)

Sistema 68 no Studio. Resumo do estudo de 2026-11-29 sobre os 1.045 exemplos válidos de `exemplos/contabil/` (559 relatórios e 486 scripts; 788 da Betha e 257 próprios da Custom). Cada afirmação cita onde foi vista. Nada daqui foi testado ainda numa demanda do agente; o que é dedução diz "provável".

O catálogo automático de campos está em `fontes-observadas.md`. Para campos que nenhum exemplo usa, consulte a API de metadados (`conhecimento/_geral/licoes/2026-11-29-campos-das-fontes-pela-api-de-metadados.md`). Pagamento, despesa extra e conta bancária vistos pelo Tesouraria estão em `conhecimento/tesouraria/fontes.md`; aqui fica só o que o Contábil mostra a mais.

## Demonstrativos da Lei 4.320, DCASP, balancetes, razão e diário

### Visão geral: que fonte usar em cada demonstrativo

Sistema 68 no Studio (`/sistemas/68/` no `origem_url` das fichas do tema).

| Demonstrativo | Fonte principal nos exemplos | Visto em |
|---|---|---|
| Balancete de verificação (saldo anterior, débito, crédito, saldo atual por conta) | `balanceteDinamico`; com conta corrente, `balanceteDinamicoContaCorrente` | `balancete-de-verificacao` |
| Balanço patrimonial (Anexo 14) | `contaContabil` (estrutura das linhas) + `balanceteDinamico` (saldos) + `balanceteMensalContaCorrente` (superávit financeiro por recurso) | `anexo-14-balanco-patrimonial` |
| DVP (Anexo 15) | `contaContabil` (grupos 3 e 4) + `balanceteDinamico` | `anexo-15-demonstrativo-das-variacoes-patrimoniais-relatorio` |
| DMPL (Anexo 19) | `balanceteDinamico` (grupo 23) | `anexo-19-demonstracao-das-mutacoes-do-patrimonio-liquido-dmpl` |
| Balanço financeiro (Anexo 13) | `balanceteDinamico` (caixa 111, transferências 351/451) + `balanceteDinamicoContaCorrente` (113, 114, 1213) + fontes orçamentárias | `anexo-13-balanco-financeiro-rj` |
| DFC (Anexo 18) | `balanceteMensalDisponibilidade`, `balanceteMensalEmpenhos`, `saldoInicialEmDinheiro` (não usa o balancete contábil) | `anexo-18-demonstracao-dos-fluxos-de-caixa-relatorio` |
| Anexos orçamentários (1, 2, 6, 7, 9, 10, 11, 12) e balancetes da receita e da despesa | `movimentacaoBalanceteMensalReceita` e `movimentacaoBalanceteMensalDespesa` | `anexo-01-...`, `anexo-12-balanco-orcamentario-relatorio`, `balancete-da-receita`, `balancete-dinamico-da-despesa-rj` |
| Livro diário | `registroContabil` | `livro-diario` |
| Razão | `registroContabil` (lançamentos) + `balanceteDinamico` (saldos); com conta corrente, `contaCorrenteRegistroContabil` + `balanceteMensalContaCorrente` | `livro-razao`, `razao-analitico-continuo` |
| Balancete extraorçamentário (resumo) | `saldosDisponibilidadeRecursos` | `balancete-extraorcamentario-resumo` |

### Parâmetros obrigatórios das fontes contábeis (o "parametros:" da busca)

As fontes do plano de contas **não filtram entidade e exercício pelo critério**: recebem tudo no mapa `parametros:`. Uma busca por entidade.

| Fonte | Chaves de `parametros:` | Período |
|---|---|---|
| `balanceteDinamico`, `balanceteDinamicoContaCorrente`, `...Resumido`, `...ComSaldo` | `exercicio` (ano), `entidadeId` (um id), `configuracaoPlanoContasId`, `dataInicial`, `dataFinal` (texto `yyyy-MM-dd`) | nas chaves `dataInicial`/`dataFinal` |
| `registroContabil`, `contaCorrenteRegistroContabil`, `balanceteMensalContaCorrente` | `exercicio`, `entidadeId`, `configuracaoPlanoContasId` | no critério: `data >= X and data <= Y` (sem aspas) |
| `saldosDisponibilidadeRecursos` | `dataInicial`, `dataFinal` | nas chaves |

```groovy
p_configPlanoContas = Dados.contabilidade.v1.parametroEscrituracao.busca(criterio: "entidade.id = $entidade.id and exercicio.ano = $p_exercicio",
                                                                         campos: "configuracao.id", primeiro: true).configuracao?.id?:0;
p_balancete = [exercicio: p_exercicio, entidadeId: entidade.id, configuracaoPlanoContasId: p_configPlanoContas,
               dataInicial: p_dataInicial, dataFinal: p_dataFinal]
```

Visto em: `balancete-de-verificacao` (linhas 483–492), `anexo-15-...-relatorio` (linhas 220–230), `anexo-13-balanco-financeiro-rj` (linhas 1595–1602), `livro-diario` (linhas 45–50, sem datas), `livro-razao` (linhas 177–180 e 354–360), `custom-comparando-saldos-do-balancete-dinamico` (linhas 30–39). `entidadeId` recebe **um** id: todos os exemplos fazem um laço por entidade.

### Dados.contabilidade.v1.parametroEscrituracao

Para que serve: dá o plano de contas (`configuracao.id`) de cada entidade e exercício. Sem ele não se busca nenhum saldo.

- Critério: `entidade.id = X and exercicio.ano = AAAA`; ou `entidade.id in (...)` com `campos: "configuracao.id, entidade.id"` para várias entidades de uma vez (`anexo-14-balanco-patrimonial`, linhas 318–322).
- Campos vistos: `configuracao.id`, `configuracao.descricao`, `entidade.id`, `exercicio.ano`, `id`.
- Armadilha: pode vir `configuracao.id` 0 ou nulo; `anexo-14` pula a entidade (linha 324: `if(config.configuracao.id == 0 || config.configuracao.id == null) continuar()`).
- Atalhos nos componentes: `utilitarios.getPlanoContas(String.valueOf(idEntidade), exercicio)` (`anexo-19-...-dmpl`, linha 112) e uma função local `getPlanoContas` em `plano-de-contas` (linhas 30–38).

### Dados.contabilidade.v1.balanceteDinamico

Para que serve: saldo anterior, débitos, créditos e saldo atual de cada conta do plano no período. É a base do balancete de verificação, BP, DVP, DMPL e do saldo do razão.

**Filtro (critério)**: campos da conta e da identificação. O período e a entidade vão em `parametros:` (tabela acima).
- `conta.mascara like '1*'` (curinga `*`; `?` = um dígito). Ex.: `"(conta.mascara like '3*' or conta.mascara like '4*') and conta.nivel >=2 and conta.nivel <= $nivel and identificacao.tipo != 'E'"` (`anexo-15-...-relatorio`, linha 232).
- `conta.nivel <= N`, `conta.tipo = 'A'` (analítica) (`anexo-19`, linha 124; `anexo-13-balanco-financeiro-rj`, linha 1605).
- `conta.id in (...)` (`livro-razao`, linha 365).
- `identificacao.tipo != 'E'` / `!= 'A'` / `= 'I'` (ver "Valores de identificacao.tipo").
- `exercicio.ano = X` aparece no critério de `balancete-de-verificacao` (linha 767) e `anexo-13-...-rj` (linha 1605), mas `anexo-15`, `anexo-19` e `custom-comparando-saldos` não usam: o exercício já vai em `parametros:`.
- `contaAnalitica.mascara not like '????2*'` (exclui intra OFSS) (`anexo-15-...-relatorio`, linha 236).
- Sem critério nenhum também funciona: `fonteBD.busca(campos:"saldoAtual, conta(mascara)", parametros:parametrosBD)` (`custom-comparando-saldos-do-balancete-dinamico`, linha 39).

**Campos vistos**

| Campo | Significado | Visto em |
|---|---|---|
| `saldoAnterior`, `saldoAtual` | saldo antes do período e no fim do período. **Com sinal**: positivo = devedor, negativo = credor | balancete-de-verificacao (linhas 149–170), anexo-19 (linha 133), livro-razao (linhas 373–376) |
| `totalDebito`, `totalCredito` | movimento do período, sempre positivos | balancete-de-verificacao (linhas 804–805), anexo-13-...-rj (linhas 1640–1658) |
| `conta(id, mascara, mascaraFormatada, mascaraReduzida, mascaraReduzidaFormatada, descricao, tipo, nivel)` | conta. `tipo`: `'A'` analítica, `'S'` sintética | balancete-de-verificacao (linhas 519, 766), anexo-14 (linha 815) |
| `contasSuperiores(id, mascara, mascaraReduzidaFormatada, descricao, nivel, tipo)` | lista das contas-mãe da conta (sintéticas). `contasSuperiores[0]` é a de nível mais alto (provável, pelo uso em `balancete-de-verificacao`, linhas 571 e 682) | balancete-de-verificacao (linhas 580–596), anexo-14 (linhas 815 e 859) |
| `contasCorrentes(contaCorrente(lote, descricao, componentes(posicao, propriedade, valor)), saldoAtual)` | catálogo diz que existe também aqui | `fontes-observadas.md` |

Armadilhas:
- Busca com só `conta.tipo = 'A'` + soma das sintéticas é o jeito seguro de não somar duas vezes (ver padrões). Se pedir todos os níveis, cada sintética já traz o total das filhas.
- `livro-razao` ordena por `"conta.mascara asc, documento.id asc"` (linha 366); `documento.id` não é campo desta fonte. Executa, mas não copie.

### Dados.contabilidade.v1.balanceteDinamicoContaCorrente (e `...Resumido`, `...ComSaldo`)

Para que serve: o mesmo balancete, aberto por conta corrente (recurso, credor, indicador de superávit financeiro...).

**Filtro (critério)**: os do `balanceteDinamico` mais:
- `lote = 'Gerencial'` (ou `'SIM-AM'`, `'PCASP'`, `'e-Sfinge'`): lote da configuração de conta corrente.
- `descricao = 'Destinação de recurso'` / `'Credor'` / `'Indicador de superávit financeiro'`: nome da conta corrente.
- `componentes.propriedade = 'Núm. recurso'`, `componentes.valor in ('F')`.

```groovy
criterioFonte = "lote = '$configuracaoContaCorrente.lote'"
criterioFonte += " and descricao = '$configuracaoContaCorrente.descricao'"
criterioFonte += " and componentes.propriedade = '$configuracaoContaCorrente.componente'"
criterioFonte += " and componentes.valor in ($conteudoComponente)"   // valores já com aspas simples
```

Visto em: `balancete-de-verificacao` (linhas 519–538); `anexo-13-balanco-financeiro-rj` (linha 1660–1661: `lote = 'PCASP' and componentes.valor = 'F'`); `quadro-demonstrativo-...` (linha 173: `componentes.propriedade = 'Núm. recurso'`).

**Campos vistos**: `conta(...)` como no `balanceteDinamico`; `saldoAnterior, saldoAtual, totalDebito, totalCredito` (total da conta); `contasSuperiores`; `contasCorrentes(contaCorrente(lote, descricao, componentes(posicao, propriedade, valor)), saldoAnterior, saldoAtual, totalDebito, totalCredito)` (um item por conta corrente).

- Texto do conta corrente: `contaCorrentes.contaCorrente.componentes.sort{it.posicao}.valor.join('  ')` (`balancete-de-verificacao`, linha 629).
- Valor do recurso: `ccContaCorrente.contaCorrente.componentes.valor[0]` (`quadro-demonstrativo-...`, linha 196).
- `...Resumido`: mesma forma, `criterio: "lote = '...' and conta.id = X"`; usado quando o lote tem mais de uma conta corrente na mesma conta contábil (`balancete-de-verificacao`, linhas 666–676).
- `...ComSaldo`: só aparece em scripts de encerramento/abertura (49 scripts), com `conta.tipo = 'A' and conta.id in (...)` e os mesmos `parametros`. Provável: devolve só contas correntes com saldo.

### Dados.contabilidade.v1.balanceteMensalContaCorrente

Para que serve: movimento **mensal** (débito e crédito) por conta e conta corrente. Os exemplos somam os meses para ter saldo até uma data.

- `parametros: [exercicio, entidadeId, configuracaoPlanoContasId]`, sem datas.
- Critério: `data >= $dataIni and data <= $dataFin` (sem aspas) + `conta.mascara like ...` + `descricao = 'Indicador de superávit financeiro'` (nome da conta corrente) (`anexo-14`, linha 679; `quadro-demonstrativo-...`, linha 250). Saldo até a véspera: `data <= $dataSaldoInicial and conta.id in (...)` (`livro-razao`, linha 208).
- Campos: `conta(mascara, mascaraFormatada, mascaraReduzidaFormatada, descricao, tipo, nivel)`, `mes`, `identificacao`, `valorDebito`, `valorCredito`, `contaCorrente(lote, descricao, componentes(posicao, propriedade, valor))`.
- Saldo = soma de `valorDebito - valorCredito` (`livro-razao`, linhas 221–227). Para passivo, os exemplos usam `valorCredito - valorDebito` (`anexo-14`, linha 775).
- Indicador de superávit: componente `propriedade == "Atributo"` com `valor == "F"` (financeiro) (`quadro-demonstrativo-...`, linha 271). Provável: `"P"` = permanente.

### Dados.contabilidade.v1.registroContabil

Para que serve: cada lançamento contábil (partida). Base do livro diário e da lista de lançamentos do razão.

- `parametros: [entidadeId, exercicio, configuracaoPlanoContasId]` (`livro-diario`, linhas 46–50).
- Critério: `data >= $dataInicial and data <= $dataFinal` (sem aspas) (`livro-diario`, linha 57); `conta.id in (...)`, `identificacao.tipo != 'I'` (`livro-razao`, linha 391); `documento.documentoEscrituracaoNumeroControle in ('...')`, `documento.documentoEscrituracaoId in ('...')`, `evento.numeroEvento in (...)`, `conta.mascara in ('...') and tipo = 'D'`, `contasCorrentes.componentes.valor in ('...')` (`relatorio-de-lancamento-contabil`, linhas 45–66).

| Campo | Significado | Visto em |
|---|---|---|
| `valor`, `tipo` | valor e lado: `'D'` débito, `'C'` crédito | livro-diario (linhas 72–73) |
| `data`, `historico`, `identificacao` | data, histórico, tipo do lançamento | livro-diario, livro-razao |
| `conta(id, mascara, mascaraFormatada, mascaraReduzida, mascaraReduzidaFormatada, descricao, tipo, nivel)` | conta | livro-diario (linha 55) |
| `documento(id, tipo, documentoOrigemId, tipoSubdocumento, subdocumentoOrigemId, documentoEscrituracaoId, documentoEscrituracaoNumeroControle, estorno)` | documento que gerou o lançamento. `documentoEscrituracaoNumeroControle` é o número do lançamento no diário | livro-diario (linhas 53, 64) |
| `documento.id` | vem codificado em Base64: `BaseCodec.padrao64().decodifica(rgc.documento.id).texto()` | livro-diario (linha 65) |
| `evento(numeroEvento, descricaoEvento, aplicabilidade)` | evento contábil | livro-diario (linha 54), relacao-de-escrituracao-de-documentos (linha 279) |
| `contasCorrentes(valor, lote, descricao, tipo, chaveContaCorrente, componentes(posicao, propriedade, valor))` | contas correntes do lançamento | relatorio-de-lancamento-contabil (linha 70) |
| `registroContabilId`, `exercicio(ano)`, `entidade(id)`, `configuracao(id, descricao)` | ids | livro-diario, relacao-de-escrituracao-de-documentos |

### Dados.contabilidade.v1.contaCorrenteRegistroContabil

Lançamentos com o conta corrente já "achatado" na linha. Usado no razão por conta corrente.
- Critério: `entidade.id = $entidade and data <= $dataFinal and data >= $dataInicial and conta.id in (...) and identificacao.tipo != 'I'`, com os mesmos `parametros` do `registroContabil` (`livro-razao`, linhas 242–244).
- Campos: os do `registroContabil` (sem `contasCorrentes`) + `contaCorrenteRegistroContabilId`, `lote`, `descricao`, `componentes(posicao, propriedade, valor)` (`livro-razao`, linhas 236–238).

### Dados.contabilidade.v1.contaContabil e contasContabeisExercicios

**contaContabil**: o plano de contas. Usado para montar **todas** as linhas do BP e da DVP, mesmo sem saldo.
- Critério: `configuracao.id = $configPlano` + `mascara like '1%'` + `nivel >=2 and nivel <= $nivel` (`anexo-14`, linha 338; `anexo-15-...-relatorio`, linha 81); `id in (...)` (`livro-razao`, linha 185); `dataVigenciaInicial = X`, `dataVigenciaFinal = Y` (`plano-de-contas`, linhas 44–50).
- Campos: `id, configuracao.id, mascara, mascaraFormatada, mascaraFormatadaReduzida, descricao, nivel, tipo, funcao, dataVigenciaInicial, dataVigenciaFinal`; `camposAdicionais.padrao.conta_stn`, `camposAdicionais.padrao.contaContabil_tce` (catálogo).
- **Armadilha de nome**: aqui é `mascaraFormatadaReduzida`; no `balanceteDinamico` é `conta.mascaraReduzidaFormatada` (`anexo-14`, linhas 337 e 815).

**contasContabeisExercicios**: contas do exercício, para validar a seleção do usuário.
- Critério: `entidade.id = X and exercicio.ano = Y and mascara in ('...')` ou `mascara like '...%'` (`livro-razao`, linhas 60–75); `mascara in ('$conta') and exercicio.ano = $p_exercicio` (`balancete-de-verificacao`, linha 441).
- Campos: `id, mascara, tipo`. Aqui `tipo == "ANALITICO"` (texto longo), diferente do `'A'` do balancete (`balancete-de-verificacao`, linha 453).
- O razão confere se a conta escolhida pertence ao plano do exercício: compara `contaContabil.configuracao.id` com `parametroEscrituracao.configuracao.id` e suspende se diferente (`livro-razao`, linhas 82–87).

### Dados.contabilidade.v1.configuracaoContaCorrenteComponentes

Traduz os parâmetros de conta corrente do relatório (ids) para lote, descrição e componente.
- Critério: `configuracao.id = X` (parâmetro "Conta corrente"); `configuracao.descricao = '...' and id in (...)` (parâmetro "Componente") (`balancete-de-verificacao`, linhas 275–293); `componente.exercicio.ano = X and configuracao.entidade.id in (...) and configuracao.lote = '...' and configuracao.descricao = '...' and componente.descricao = '...'` (linhas 363–382).
- Campos: `id, posicao, componente(id, descricao, entidade(id, nome)), configuracao(id, lote, descricao, exercicio.ano, entidade(id, nome))`.

### Dados.contabilidade.v1.movimentacaoBalanceteMensalDespesa

Para que serve: execução da despesa por mês, já somada por dotação, recurso e natureza. Base dos anexos 1, 2, 6, 7, 9, 11, 12 e dos balancetes da despesa.

- Critério: `exercicio.ano = X` + `mes = N` ou `mes <= $mesFim` ou `mes >= 1 and mes <= $mesFim` + `entidade.id in (...)`. Filtros comuns: `recurso.id in (...)`, `recurso.numero in ('...')`, `recurso.tipo = 'ORDINARIO'|'VINCULADO'`, `recurso.superavitFinanceiro = true`, `despesa.organograma.id in (...)`, `despesa.funcao.id`, `despesa.subfuncao.id`, `despesa.programa.id`, `despesa.acao.id`, `despesa.numero in (...)`, `despesa.natureza.numero like '3190%'` / `empenho.natureza.numero like '...%'` (`balancete-da-despesa-rj`, linhas 245–310 e campos na 312–316; `anexo-12-...-relatorio`, linhas 644–653 e 658–662).
- Campos (os vistos em uso): `exercicio.ano`, `mes`, `entidade(id, nome, cnpj)`, `valorPrevisto`, `valorAlteracao`, `valorEmpenhado`, `valorLiquidado`, `valorPago`, `valorBloqueado`, `recurso(id, numero, descricao, tipo, camposAdicionais.padrao.recursos_tce)`, `despesa(id, numero, programa(numero, descricao), acao(numero, descricao), organograma(id, numero, descricao, configuracao.id), funcao(id, numero, descricao), subfuncao(id, numero, descricao), natureza(id, numero, descricao, nivel))`, `empenho(natureza.id, natureza.numero, recursoVinculo.recurso(...))`, `naturezaNivel1..naturezaNivel10(id, numero, nivel, descricao, tipo)`, `tipoRegistro`.
- **Os valores são do mês** (movimento), não acumulados: os exemplos somam os meses (`balancete-dinamico-da-despesa-rj`, linhas 263–272).
- Dotação atualizada = `valorPrevisto + valorAlteracao` (`anexo-12-...-relatorio`, linha 669; `balancete-dinamico-da-despesa-rj`, linha 241).
- `naturezaNivelN.id == 0` quando a natureza não tem aquele nível (`anexo-12-...-relatorio`, linhas 445 e 710).
- Natureza da despesa no nível do elemento: a linha pode trazer `despesa.natureza` (dotação) e `empenho.natureza` (desdobramento do empenho). `anexo-02-...-relatorio` usa o nível de `empenho.natureza` para escolher qual `naturezaNivelN` mostrar (linhas 80–105).
- Intra-orçamentária: modalidade `91`, `despesa.natureza.numero.subTexto(2,2) == '91'` (`anexo-01-...`, linha 571).

### Dados.contabilidade.v1.movimentacaoBalanceteMensalReceita

Para que serve: receita prevista, alterações e realizada por mês, natureza e recurso.
- Critério: `exercicio.ano = X and entidade.id in (...)` + `mes = N` ou `mes >= 1 and mes <= $mesFim`; `receita.natureza.numero like '1%'`; `recurso.id in (...)`, `recurso.tipo = '...'`; `receita.numero in (...)`; `receita.organograma.id in (...)`; `deducaoExercicio.id in (...)`; `deducaoExercicio.id is null` (sem deduções) (`balancete-da-receita`, linhas 330–373; `anexo-01-...`, linhas 244–250).
- Campos: `exercicio.ano`, `mes`, `entidade(id, nome)`, `valorPrevisto`, `valorAlteracao`, `valorRealizado`, `receita(id, numero, organograma(numero, descricao), natureza(id, numero, descricao, tipo, nivel, marcadores, lotesMarcadores, naturezaReceitaPai(numero)))`, `recurso(numero, descricao)`, `deducaoExercicio(id, deducaoReceita(id, descricao))`, `naturezaNivel1..10(numero, descricao, tipo)`.
- Linha de **dedução**: `deducaoExercicio.id > 0` (`anexo-01-...`, linha 262). Provável: o `valorRealizado` da dedução vem negativo (o Anexo 1 soma as deduções na receita quando o usuário pede "sem deduções", linhas 378–409).
- Intra: natureza começando por `7` (corrente) ou `8` (capital) (`anexo-01-...`, linhas 248–250, 263).
- Natureza `999...` = recursos arrecadados em exercícios anteriores; o Anexo 12 trata à parte (`anexo-12-...-relatorio`, linhas 432–436).
- `receita.natureza.tipo == "ANALITICO"` marca a natureza de último nível (`balancete-da-receita`, linhas 466–470).

### Dados.contabilidade.v1.parametrosOrcamentarios, niveisRecursos, niveisOrganogramas, recursos, organogramas

- `parametrosOrcamentarios`: `criterio: "exercicio.ano = X"`, `campos: "configNaturezaDespesa.id, configNaturezaReceita.id, configOrganograma.id, configRecurso(id, emUso), configFuncional.id"`, `primeiro: true` (`balancete-de-verificacao`, linhas 235–237; `balancete-da-despesa-rj`, linhas 119 e 162). Dá as configurações para buscar recursos, níveis e organogramas.
- `niveisRecursos`: `criterio: "configuracao.id = $idConfigRecurso"`, `campos: "nivel, descricao, digitos"` (também `separador`) (`balancete-da-despesa-rj`, linha 125).
- `niveisOrganogramas`: `criterio: "configuracao.id = X"` (e `nivel in (1,2)`), `campos: "configuracao.id, nivel, digitos, descricao"` (`anexo-02-...-relatorio`, linhas 283–292; `balancete-da-despesa-rj`, linha 165).
- `recursos`: `criterio: "configuracao.id = $config.configRecurso.id"`, `campos: "id, numero, descricao, tipo, marcadores"` (`anexo-13-balanco-financeiro-relatorio`, linhas 6–15; `balancete-de-verificacao`, linha 18).
- `organogramas`: `criterio: "configuracao.id = X and numero = '...'"`, `campos: "nivel"` (`anexo-11-comparativo-da-despesa-autorizada-com-a-realizada`, linha 169).
- `loa`: no tema, só aparece em código comentado que traduzia o id da LOA para o ano (`balancete-dinamico-da-despesa-rj`, linhas 87–88; `balancete-da-despesa-rj`, linhas 72–73). Os relatórios do tema recebem o **ano** direto no parâmetro `exercicio`.

### Dados.contabilidade.v1.saldosDisponibilidadeRecursos

Balancete extraorçamentário por recurso.
- `parametros: ["dataInicial": X, "dataFinal": Y]`; critério `entidade.id = $entidade and enquadramento = 'COMPROMETIDO' and (retencaoExercicio.id is not null or receitaExtraExercicio.id is not null)`.
- Campos: `entidade(nome, id)`, `recurso(numero, descricao)`, `saldoAnterior`, `saldoEntrada`, `saldoSaida`, `saldoAtual`, `receitaExtraExercicio(receitaExtra(descricao))`, `retencaoExercicio(retencao(descricao))`.
- Visto em: `balancete-extraorcamentario-resumo` (linhas 32–39).

### Valores de `identificacao.tipo`

Os exemplos filtram lançamentos pela identificação. O significado é **provável** (deduzido do nome dos scripts onde aparece):

| Valor | Provável significado | Uso nos exemplos |
|---|---|---|
| `'E'` | encerramento do exercício | `!= 'E'` na DVP (`anexo-15-...-relatorio`, linha 232), no BP para contas 622130/631 (`anexo-14`, linha 1117) e no Anexo 13 (`anexo-13-...-rj`, linha 1605): sem isso, as contas de resultado zeram em dezembro |
| `'A'` | abertura do exercício (saldos de abertura) | `!= 'A'` na DMPL para separar o movimento do ano do saldo inicial (`anexo-19`, linha 256); `= 'A'` nos scripts `conta-correntes-saldos-abertura-siconfi-*` |
| `'I'` | inscrição de saldos iniciais | `!= 'I'` nos lançamentos do razão (`livro-razao`, linhas 242 e 391); `= 'I'` no saldo inicial do razão quando o período começa em 01/01 (`razao-analitico-continuo`, linha 206) |
| `'D'` | lançamento do dia a dia | `in ('D','A','I')` nos scripts `gerar-arquivo-siconfi-msc-*` |

No `balancete-de-verificacao` o parâmetro `contexto` (lista múltipla) vira `identificacao.tipo = 'X' or ...` (linhas 471–479).

### Máscara da conta contábil

- Primeiro dígito = classe: 1 ativo, 2 passivo e PL, 3 VPD, 4 VPA, 5 e 6 orçamentário, 7 e 8 controle. Para saldo zero, `balancete-de-verificacao` usa D nas classes 1, 3, 5, 7 e C nas 2, 4, 6, 8 (linhas 158–165).
- **Intra OFSS**: 5º dígito igual a 2. Para tirar no consolidado: `conta.mascara not like '????2*'` (`anexo-14`, linha 342; comentário na linha 341) ou `'231?2*'` (`anexo-19`, linha 124).
- `conta.mascara` é o número sem pontos; `mascaraFormatada` com pontos; `mascaraReduzidaFormatada` com pontos e sem os níveis zerados do fim (provável, pelo uso como texto da linha).
- Nível máximo da conta muda por UF: `utilitarios.nivelContasUf()[uf].nivel`; o parâmetro `nivel = '10'` vira esse nível (`balancete-de-verificacao`, linhas 239–241).

### Armadilhas (fontes)

- **Uma entidade por busca** nas fontes do plano de contas (`entidadeId` em `parametros:`). Consolidado = laço por entidade + soma no mapa.
- **Plano de contas por entidade e exercício**: sempre buscar `parametroEscrituracao` dentro do laço de entidades.
- **Sinal do saldo**: passivo, PL e VPA vêm negativos. Os exemplos multiplicam por `-1` para mostrar positivo (`anexo-14`, linhas 868–903; `anexo-13-...-rj`, linha 1618; `quadro-demonstrativo-...`, linhas 213 e 217).
- **Datas**: em `parametros:` vão como texto `yyyy-MM-dd`; no critério, sem aspas (mesma regra de `conhecimento/_geral/armadilhas.md`).
- **Curinga do `like`**: em `conta.mascara` os exemplos usam `*` (146 vezes) e `?`; em natureza, recurso, organograma e no `contaContabil.mascara` usam `%` e `_`. Os dois estilos aparecem até na mesma frase (`anexo-14`, linha 342: `mascara like '1%' ... mascara not like '????2*'`) e em `balanceteDinamicoContaCorrente` com `%` (`anexo-13-...-rj`, linha 1660). Provável: os dois funcionam. Prefira `*`/`?` em `conta.mascara`.
- `movimentacaoBalanceteMensal*` traz valores **do mês**; o "até o mês" é soma.

## Execução da despesa e da receita

### Três jeitos de obter valores da execução

Os exemplos usam três camadas. Escolha pela pergunta do relatório.

| Camada | Fontes | Quando usar | Visto em |
|---|---|---|---|
| Documento | `empenhos`, `anulacoes.empenhos`, `liquidacoesEmpenhos`, `anulacoes.liquidacoesEmpenhos`, `pagamentosEmpenhos`, `anulacoes.pagamentosEmpenhos`, `retencoes.*` | nota de um documento; histórico com número, data, motivo | `nota-de-empenho`, `movimentacao-de-empenhos-rj` |
| Movimentação por empenho | `movimentacaoContabilEmpenho` | relação de empenhos com empenhado, liquidado, pago, retido e restos numa busca só | `relacao-de-empenho`, `relacao-de-empenhos-rj` |
| Balancete | `balanceteRestosDiario`, `balanceteDiarioEmpenhos`, `balanceteAnualEmpenhos`, `balanceteOrcamentarioDespesaAnual` | restos a pagar por ano de origem; empenhos com movimento no período; dotação | `relacao-de-resto-a-pagar`, `relacao-de-empenho`, `nota-de-empenho` |

### Dados.contabilidade.v1.empenhos

Para que serve: o empenho, com dotação, credor, processo, contrato e recurso.

Campos vistos em uso (além dos já listados no Tesouraria):

| Campo | Significado | Visto em |
|---|---|---|
| `id`, `numeroCadastro.numero`, `exercicio.ano`, `data`, `valor`, `especificacao`, `entidade(id, nome)` | identificação e valor emitido | `nota-de-empenho` (linhas 117–152) |
| `numero` | usado como filtro (`numero in (...)`) e lido como número do empenho. Parece ser o mesmo que `numeroCadastro.numero`; não confirmado | `relacao-de-empenhos-rj` (linha 173), `despesas-em-aberto-por-data-de-vencimento` (linha 296) |
| `tipo` | `'ORDINARIO'` é o único valor visto nos critérios. A nota só lista pagamentos de empenho ordinário | `nota-de-empenho` (linha 747), `relacao-de-empenhos-rj` (linha 458, `tipo.esquerda(1)`) |
| `identificador` | `CREDOR`, `CONVENIO`, `ADIANTAMENTO`, `PROCESSO`, `CONTRATO`, `FOLHA`, `DIARIA`, `PRECATORIO`, `DIVIDA` | `nota-de-empenho-rj` (linhas 226–247) |
| `natureza(numero, descricao)` | natureza (elemento/desdobramento) do empenho | `nota-de-empenho` (linha 122) |
| `despesa(id, numero, natureza, organograma(numero, descricao, organogramaPai(...)), funcao, subfuncao, programa, acao, loa.exercicio.ano, loa.ppa.quadrienio(inicio, fim))` | dotação | `nota-de-empenho` (linhas 123–150) |
| `recursoVinculo.recurso(id, numero, descricao, tipo, superavitFinanceiro)` | recurso da dotação. `tipo`: `ORDINARIO`/`VINCULADO` | `nota-de-empenho` (linhas 132, 644) |
| `recursoVinculoDetalhamento.recurso(...)`, `recursoVinculoDetalhamento.id` | recurso detalhado (executado). A Betha usa este quando existe e cai para `recursoVinculo` | `nota-de-empenho` (linhas 481–484), `relacao-de-resto-a-pagar` (linhas 737–760) |
| `contaBancariaCredor(id(contaId), padrao, conta(numero, digito, tipo, banco(...), agencia(...)))` | conta do credor gravada no empenho. Vazia quando `id.contaId` não vem | `nota-de-empenho` (linhas 124, 561) |
| `processoAdministrativo(id, processoId, numeroProcesso, anoProcesso, modalidade, numeroContratacao, anoContratacao, contrato(numeroContratacao, anoContratacao, numeroSolicitacaoFornecimento, anoSolicitacaoFornecimento, alteracaoContratual(sequencial)))` | processo de compra. Vazio vem como `0/0` | `nota-de-empenho` (linhas 146–151, 655–662) |
| `contrato(id, contratacaoId, numeroContratacao, anoContratacao, ...)` | contrato direto (identificador `CONTRATO`) | `nota-de-empenho` (linhas 149, 693) |
| `estadoCadastro.prontoOuEmConversao` | só no critério (ver "Filtros de estado") | `nota-de-empenho` (linha 172) |
| `divida(numero, credor(...))`, `diaria.id`, `precatorio.id`, `convenio.convenioId`, `marcadores`, `lotesMarcadores`, `despesaLancada` | vínculos e marcadores. `diaria.id` vem 0 quando não há diária | `relacao-de-empenho` (linhas 909–916), `demonstrativo-das-diarias-concedidas` (linha 78) |
| `camposAdicionais.padrao.<campo>` | processo, contrato e justificativas gravados como campo adicional. Os nomes são do cliente (`processo_desp`, `ano_processo_desp`, `processo_desp_SEI`, `cat_Ordem`...) | `nota-de-empenho-rj` (linhas 307–316), `relacao-de-empenhos-rj` (linha 187) |

Filtros vistos: `id in (...)`, `entidade.id in (...)`, `exercicio.ano`, `numeroCadastro.numero in (...)`, `data >= X and data <= Y`, `despesa.numero`, `despesa.funcao.id`, `despesa.programa.id`, `despesa.acao.numero like 'X%'`, `despesa.organograma.numero like 'X%'`, `natureza.numero like 'X%'`, `credor.id`, `tipo not in ('...')`, `divida.id`, `precatorio.id`, `processoAdministrativo.anoProcesso`, `processoAdministrativo.numeroProcesso`, `empenho.valor` entre valores (`relacao-de-empenho`, linhas 779–916).

Armadilhas:
- Filtro de organograma e ação por número usa `like 'X%'` com o número sem pontos (`Caracteres.substituir(num, ".", "")`), para pegar os filhos (`relacao-de-empenho`, linhas 876–888 e 940–962).
- O parâmetro de valor final passa por `toBigDecimal().toPlainString()` para não sair em notação científica no critério (`relacao-de-empenho`, linha 783, comentário `@CON-123269`).

### Anulação e complemento de empenho

| Fonte | Campos | Filtros | Visto em |
|---|---|---|---|
| `anulacoes.empenhos` | `id`, `numeroCadastro.numero`, `anulacao(id, data, valor, motivo, entidade(id, nome), exercicio.ano)`, `empenho(...)`, `cancelamentoResto`, `cancelamentoConcomitante` | `empenho.id in (...)`, `anulacao.entidade.id`, `anulacao.exercicio.ano`, `anulacao.data`, `estadoCadastro.prontoOuEmConversao = true`, `cancelamentoResto = true` | `nota-de-anulacao-de-empenho` (linhas 162–190), `relacao-de-cancelamento-de-resto-a-pagar-rj` (linha 890) |
| `complementosEmpenhos` | `valor`, `data`, `motivo`, `numeroCadastro.numero`, `empenho(id, ...)` | `empenho.id = X` | `nota-de-empenho` (linhas 521–529), `nota-de-subempenho` (linha 457) |

- `cancelamentoResto = true` separa o cancelamento de restos a pagar da anulação comum. `cancelamentoConcomitante` vem verdadeiro em parte deles; `relacao-de-cancelamento-de-resto-a-pagar-rj` descarta esses (linha 896). O que "concomitante" significa não está nos exemplos.
- Anulação sem número: `movimentacao-de-empenhos-rj` filtra `numeroCadastro.numero != 0` em todas as anulações (linhas 275–380; o comentário da linha 1 cita um ticket para "anulações sem número de cadastro"). `nota-de-liquidacao-rj` usa `numeroCadastro.numero is not null` (linha 395). Provável: são lançamentos automáticos sem documento próprio.
- O complemento soma ao valor do empenho: `valorEmpenhos += vlComplemento` (`nota-de-empenho`, linha 529).

### Liquidação, em liquidação e suas anulações

| Fonte | Campos | Filtros | Visto em |
|---|---|---|---|
| `liquidacoesEmpenhos` | `id`, `numeroCadastro.numero`, `exercicio.ano`, `data`, `valor`, `especificacao`, `entidade(id, nome)`, `empenho(...)`, `diaria(id, numeroCadastro.numero)`, `restoPagar`, `camposAdicionais.padrao.*` | `empenho.id`, `empenho.exercicio.ano`, `entidade.id`, `data`, `numeroCadastro.numero`, `estadoCadastro.estado in ('PRONTO','EM_CONVERSAO')` | `relacao-de-liquidacoes-pagas-e-a-pagar-rj` (linhas 306–319), `demonstrativo-das-diarias-concedidas` (linha 81) |
| `anulacoes.liquidacoesEmpenhos` | `anulacao(valor, data, motivo, exercicio.ano)`, `numeroCadastro.numero`, `liquidacao(id, ...)`, `restoPagar`, `cancelamentoResto` | `liquidacao.id`, `liquidacao.empenho.id`, `anulacao.data`, `anulacao.entidade.id`, `restoPagar = true` | `relacao-de-cancelamento-de-resto-a-pagar-rj` (linha 907), `nota-de-liquidacao-rj` (linhas 416–430) |
| `emliquidacoesEmpenhos` | `id`, `data`, `valor`, `numeroCadastro.numero`, `exercicio.ano`, `empenho(...)` | `empenho.id in (...)` | `movimentacao-de-empenhos-rj` (linha 137) |
| `anulacoes.emliquidacoesEmpenhos` | `anulacao(exercicio.ano, data, valor)`, `numeroCadastro.numero`, `emLiquidacao.empenho(...)` | `emLiquidacao.empenho.id` | `movimentacao-de-empenhos-rj` (linha 352) |
| `retencoes.emliquidacoes` | `retencaoVinculo(valor, retencaoExercicio.retencao.descricao)` | `emLiquidacao.id = X` | `movimentacao-de-empenhos-rj` (linha 142) |

- A anulação de restos processados aparece em `anulacoes.liquidacoesEmpenhos` com `restoPagar = true` (`relacao-de-cancelamento-de-resto-a-pagar-rj`, linha 907). A de não processados, em `anulacoes.empenhos` com `cancelamentoResto = true` (linha 890).
- A diária ligada à liquidação está em `liquidacao.diaria` quando o empenho não tem `diaria` (`demonstrativo-das-diarias-concedidas`, linhas 78–91).

### Pagamento visto pelo Contábil (o que falta no Tesouraria)

- `anulacoes.pagamentosEmpenhos` tem três valores: `anulacao.valor` (bruto), `valorAnulacaoBaixa` (líquido) e `valorTotalRetencao` (retenção anulada). `relacao-de-pagamentos-efetuados-rj` usa os três (linhas 246, 320–323) e calcula bruto, desconto e pago líquido do pagamento. Provável: `anulacao.valor = valorAnulacaoBaixa + valorTotalRetencao`.
- No pagamento, a mesma separação: `valorTotalPagamento` (bruto), `valorTotalRetencao` (desconto) e `baixa.valor` (pago) (`relacao-de-pagamentos-efetuados-rj`, linhas 643–646). `nota-de-empenho` calcula o líquido como `valorTotalPagamento - valorTotalRetencao - valorAnulacaoBaixa` (linhas 345–365).
- `restoPagar` (booleano) em `pagamentosEmpenhos` e `liquidacoesEmpenhos` marca resto: `tipoDoc = restoPagar ? "RESTO" : "EMP."` (`relacao-de-pagamentos-efetuados-rj`, linhas 619 e 883). É alternativa a `empenho.exercicio.ano < exercicio`.
- `anulacoes.vinculosPagamentosLiquidacoes` tem `valor` e `pagamentoLiquidacao(liquidacao.id, pagamento.data)`: é a anulação de pagamento por liquidação (`relacao-de-liquidacoes-pagas-e-a-pagar-rj`, linhas 419–426).
- `pagamentosEmpenhos` aceita filtro `baixa.contaBancariaEntidade.id in (...)` (`relacao-de-empenho`, linha 1033).

### Dados.contabilidade.v1.movimentacaoContabilEmpenho

Para que serve: uma linha por movimento de empenho, já com os valores separados por estágio. É a base das relações de empenho da Betha e da Custom.

| Campo | Significado | Visto em |
|---|---|---|
| `tipoRegistro` | `'EMPENHO'` (execução do exercício) ou `'RESTO'` (restos) | `relacao-de-empenho` (linha 996), `relacao-de-cancelamento-de-resto-a-pagar-rj` (linha 452) |
| `exercicio.ano`, `dataMovimentacao`, `entidade(id, nome)` | exercício e data do movimento | `relacao-de-empenhos-rj` (linha 257) |
| `empenho(...)` | o empenho, com os mesmos sub-campos de `empenhos` | `relacao-de-empenhos-rj` (linhas 257–263) |
| `valorEmpenhadoBruto`, `valorEmpenhadoAnulado` | emitido e anulado | `relacao-de-empenho` (linhas 1158–1159) |
| `valorLiquidadoBruto`, `valorLiquidadoAnulado` | liquidado e anulado | idem |
| `valorBaixadoBruto`, `valorBaixadoAnulado` | pago líquido (baixa) e anulado | idem |
| `valorRetidoBruto`, `valorRetidoAnulado` | retido e anulado | idem |
| `valorInscritoRestosPagarProcessados`, `valorInscritoRestosPagarNaoProcessados`, `...NaoProcessadosEmLiquidacao` | inscrição de restos | `relacao-de-empenhos-rj` (linha 262) |
| `valorCanceladoRestosPagar*` (mesmos três sufixos) | cancelamento de restos | idem |
| `valorPagoRestosPagarProcessados`, `valorPagoRestosPagarNaoProcessados`, `valorPagoAnuladoRestosPagar*` | pagamento de restos e anulação | idem |
| `valorEmLiquidadoBruto`, `valorEmLiquidadoAnulado`, `valorSubempenhadoBruto`, `valorSubempenhadoAnulado` | em liquidação e subempenho (no catálogo; não lidos aqui) | `fontes-observadas.md` |
| `recursoEmpenho.numero`, `naturezaDespesaEmpenho`, `anoOrigemRestosPagar` | recurso, natureza e ano de origem do resto | `relacao-de-empenho` (linha 763), `fontes-observadas.md` |

Filtros e ordenação: `empenho.id in (...)`, `empenho.data`, `dataMovimentacao <= X`, `exercicio.ano`, `entidade.id`, `credor.id`, `recurso.numero`, `organograma.numero`, `acao.numero`, `funcao.numero`, `subfuncao.numero`, `programa.id`, `empenho.tipo`, `empenho.identificador`, `empenho.numero`, `empenho.naturezaDespesa.numero like 'X%'`; ordenação por `entidade.id`, `organograma.numero`, `recurso.numero`, `credor.nome`, `acao.numero`, `naturezaDespesa.numero`, `empenho.exercicio`, `empenho.numero`, `empenho.data` (`relacao-de-empenhos-rj`, linhas 233–290; `relacao-de-empenho`, linhas 1037–1043).

Armadilhas:
- `baixado` é o pago **sem** a retenção: as duas relações somam retido para chegar ao pago (`pago = retido + baixa`). Ver "Padrão: relação de empenhos".
- Uma linha por movimento: some por empenho num mapa antes de inserir (`relacao-de-empenhos-rj`, linhas 431–482).
- Os campos de filtro são planos (`credor.id`, `organograma.numero`), enquanto os de leitura vêm dentro de `empenho` (`empenho.credor.nome`).

### Dados.contabilidade.v1.balanceteRestosDiario (restos a pagar)

Para que serve: saldo de restos por empenho, ano de origem e mês.

| Campo | Significado | Visto em |
|---|---|---|
| `exercicioOrigem`, `data`, `entidade(id, nome)`, `recurso(numero)` | ano de origem do resto, data, entidade, recurso | `relacao-de-resto-a-pagar` (linha 679) |
| `empenho(id, tipo, natureza, especificacao, numeroCadastro, data, recursoVinculo, recursoVinculoDetalhamento, identificador, credor, diaria.credor, precatorio.credor, divida.credor, valor, contrato, processoAdministrativo)` | o empenho de origem | idem |
| `despesa(programa, acao, funcao, subfuncao, numero, natureza, organograma(... organogramaPai))` | dotação | idem |
| `valorRetidoBruto/Anulado`, `valorLiquidadoBruto/Anulado`, `valorInscrito*`, `valorCancelado*`, `valorPago*`, `valorPagoAnulado*` | os mesmos grupos de `movimentacaoContabilEmpenho` | idem |

Filtros: `exercicio.ano = <ano do relatório>`, `data <= X`, `anoOrigemRestosPagar = Y` (critério; o campo lido é `exercicioOrigem`), `entidade.id = X`, `mes = M`, `empenho.id in (...)`, `recurso.tipo = 'ORDINARIO'/'VINCULADO'`, `recurso.superavitFinanceiro`, `recurso.id`/`recursoEmpenho.id`, `empenho.numero`, `empenho.tipo`, `empenho.naturezaDespesa.numero like`, `organograma.numero like`, `acao.numero like` (`relacao-de-resto-a-pagar`, linhas 486–683). Também aceita filtro por valor: `valorCanceladoRestosPagarProcessados > 0` (`relacao-de-cancelamento-de-resto-a-pagar-rj`, linhas 455–466).

Armadilhas:
- A Betha busca **mês a mês** (`for (mes in 1..mesFinal)`, critério `mes = $mes`) e soma (`relacao-de-resto-a-pagar`, linhas 695–697). Não confirmado se a busca sem `mes` devolve o acumulado ou só um mês.
- Sem ano de origem informado, o relatório usa só `exercicioFinal - 1` para montar a máscara, mas não filtra o ano (linhas 472–477 e 656–676).

### Balancetes de empenho e de dotação

| Fonte | Uso | Visto em |
|---|---|---|
| `balanceteDiarioEmpenhos` | ids dos empenhos com movimento no período (`empenho(id)`; critério com `data >= X and data <= Y` e filtros com prefixo `empenho.`/`despesa.`) | `relacao-de-empenho` (linhas 978–981) |
| `balanceteAnualEmpenhos` | `valorEmpenhado` dos empenhos anteriores da mesma dotação (`despesa.id`, `empenho.numeroCadastro.numero < X`, `recurso.id`, `exercicio.ano`); ids de empenhos por credor (`empenho.credor.id`) | `nota-de-empenho` (linhas 503–509), `relacao-de-resto-a-pagar` (linha 685) |
| `balanceteOrcamentarioDespesaAnual` | `valorPrevisto` e `valorAlteracao` por `despesa.id` e `recurso.id` (dotação inicial e atualizada) | `nota-de-empenho` (linhas 297–326), `nota-de-anulacao-de-empenho` (linhas 221–228) |
| `loa.recursosDespesas` | `detalhe.valor` (dotação inicial por recurso); filtro `despesa.id`, `detalhe.recurso.id`, `exercicio.ano` | `nota-de-empenho-rj` (linhas 320–324) |
| `movimentacaoBalanceteMensalDespesa` | dotação com `tipoRegistro = 'ORCAMENTO'`, `mes = 1` (`valorPrevisto`, `valorAlteracao`) | `situacao-da-despesa-rj` (linhas 59–97) |

`balanceteMensalEmpenhos` e `balanceteRestosMensal` aparecem só em demonstrativos (anexos 8, 9, 11, 12, 13, 17, 18), fora deste tema.

### Retenções vistas pelo Contábil

**Onde a retenção acontece depende do exercício.** `parametrosOrcamentarios.estagioEfetivacaoRetencao` vale `'LIQUIDACAO'` ou `'PAGAMENTO'`. Com `LIQUIDACAO`, as retenções estão em `retencoes.liquidacoes`; com `PAGAMENTO`, em `retencoes.pagamentos` (`relacao-de-empenho`, linhas 5–12, 212 e 227–260; `relacao-de-pagamentos-efetuados-rj`, linhas 12–26).

| Fonte | Campos | Filtros | Visto em |
|---|---|---|---|
| `retencoes.liquidacoes` | `id`, `retencaoVinculo(id, valor, credor(...), retencaoExercicio(id, retencao(id, descricao, tipo, pagamentoAntecipado)))`, `liquidacao(...)` | `liquidacao.data`, `liquidacao.entidade.id`, `liquidacao.empenho.id in`, `retencaoVinculo.retencaoExercicio.id in`, `retencaoVinculo.retencaoExercicio.retencao.tipo = 'EXTRAORCAMENTARIA'` | `relacao-analitica-de-retencoes` (linhas 66–182), `extrato-de-retencoes-consignacoes-entradas-e-saidas` (linhas 106–120) |
| `retencoes.pagamentos` | `retencaoVinculo(...)`, `pagamento(id, empenho.id)` | `pagamento.id in (...)` | `relacao-de-empenho` (linhas 236–240) |
| `retencoes.anulacoes.pagamentos` | `anulacao.pagamento.id` | `anulacao.pagamento.id in (...)` | `relacao-de-empenho` (linhas 230–231) |
| `retencoes.anulacoes.liquidacoes` | `retencaoVinculo(id, valor, retencaoExercicio.retencao.id)`, `anulacao(id, data, liquidacao.id, anulacao(data, exercicio.ano))` | `anulacao.id = X`, `anulacao.liquidacao.id`, `anulacao.data`, `anulacao.entidade.id` | `movimentacao-de-empenhos-rj` (linha 315), `relatorio-de-ordem-cronologica-de-empenhos-a-pagar` (linha 83) |
| `recursos.retencoesVinculos` | `recursoVinculo(id, valor, recurso(numero, descricao))`, `retencaoVinculo(id, entidade, credor(...), retencaoExercicio(retencao(tipo, descricao, pagamentoAntecipado)))` | `retencaoVinculo.retencaoExercicio.exercicio.ano`, `retencaoVinculo.entidade.id` | `extrato-de-retencoes-consignacoes-entradas-e-saidas` (linhas 181–194) |
| `recursosSaldosIniciaisExtras` | `recursoVinculo(tipoPositivoNegativo, entidade, valor, recurso)`, `saldoInicialExtra(retencao(pagamentoAntecipado, descricao), tipoClassificacao)` | `saldoInicialExtra.data`, `saldoInicialExtra.retencao.tipo`, `saldoInicialExtra.retencao.id`, `recursoVinculo.entidade.id` | idem (linhas 62–79) |
| `ajustesRecursos` | `recursoOrigem`, `recursoDestino`, `retencaoExercicio.retencao(...)`, `data`, `valor` | `categoria = 'RETENCAO'`, `data`, `entidade.id` | idem (linhas 415–432) |
| `origensClassificacoesDespesasExtras` | `classificacaoDespesaExtra(retencao(id, descricao), despesaExtra(exercicio.ano, numeroCadastro.numero, data, baixa.data))` | `liquidacaoOrigem.id = X` | `relacao-analitica-de-retencoes` (linhas 185–188) |

- `retencao.tipo`: `'EXTRAORCAMENTARIA'` (consignação; vira despesa extra a recolher) ou orçamentária. `retencao.pagamentoAntecipado = true` é excluída do extrato de consignações (linhas 76, 123, 168, 200, 322). Há também `retencao.tipo == 'PAGAMENTO_ANTECIPADO'` em 2 fontes (grep).
- A despesa extra que recolhe a retenção tem `classificacaoDespesaExtra.tipo == 'RETENCAO_EXTRA'` (a outra vista é `'RECEITA_EXTRA'`) (`extrato-de-retencoes-consignacoes-entradas-e-saidas`, linha 325).
- Retenção → despesa extra que a paga: `origensClassificacoesDespesasExtras` com `liquidacaoOrigem.id` e o mesmo `retencao.id` (`relacao-analitica-de-retencoes`, linhas 185–195).

### Vencimentos

| Fonte | Campos | Filtros | Visto em |
|---|---|---|---|
| `vencimentos` | `valor`, `vencimento(data)`, `empenho(id, numero, anoFinal, valor, exercicio.ano)`, `liquidacao(id, data, numeroCadastro.numero, restoPagar)`, `vinculoOrigem.empenho.numero`, `empenho.marcadores` | `entidade.id`, `vencimento.entidade.id`, `vencimento.data`, `liquidacao.data`, `liquidacao.id in` | `liquidacoes-em-aberto-por-data-de-vencimento` (linhas 268–277), `relacao-de-pagamento-de-empenho` (linha 253) |
| `vencimentosDetalhamentosDocumentosPagaveis` | `detalhamento(documento(tipoDocumento, numero, id, idOrigem, numeroSubdocumento, especificacao, data, exercicio.ano, credor.nome), valor, tipoDespesaExtra, data, idOrigemDetalhamento)`, `data`, `entidade.id` | `entidade.id`, `detalhamento.documento.credor.id in` | `despesas-em-aberto-por-data-de-vencimento` (linhas 367–370) |

- Uma liquidação pode ter vários vencimentos (parcelas): os exemplos guardam lista por `liquidacao.id` (`despesas-em-aberto-por-data-de-vencimento`, linhas 181–196).
- `tipoDocumento` em `vencimentosDetalhamentosDocumentosPagaveis`: `EMPENHO` ou `DESPESA_EXTRA`; para empenho, `idOrigemDetalhamento` é o id da liquidação (linhas 383–386).
- Vencimento sem liquidação existe e é descartado (`liquidacoes-em-aberto-por-data-de-vencimento`, linha 281, comentário).
- Despesa extra tem `dataVencimento`, `situacao` (`'FECHADA'`) e `paga` (filtro `paga=false`) (`despesas-em-aberto-por-data-de-vencimento`, linhas 88–95).

### Dados.contabilidade.v1.recursosEmpenhosExercicios

O recurso do empenho **em cada exercício** (o resto pode mudar de recurso quando muda a configuração). Campos: `exercicio.ano`, `empenho(id, recursoVinculo.recurso.numero)`, `recurso(numero, descricao, superavitFinanceiro, tipo)`. Filtro `empenho.id in (...)` ou o mesmo critério da busca principal. Ordene por exercício e fique com o último (`nota-de-empenho`, linhas 421–433; `relacao-de-liquidacoes-pagas-e-a-pagar-rj`, linhas 274–285).

### Subempenhos

| Fonte | Campos | Filtros | Visto em |
|---|---|---|---|
| `subempenhos` | `id`, `numero`, `data`, `valor`, `especificacao`, `entidade(id, nome)`, `exercicio.ano`, `empenho(...)` | `numero < X and empenho.id = Y`, `entidade.id`, `exercicio.ano` | `nota-de-subempenho` (linhas 119–130, 431–432) |
| `subempenhos.anulacoes` | `anulacao(id, valor, data, entidade.id, exercicio.ano)`, `subempenho.id` | `subempenho.id in (...)`, `anulacao.exercicio.ano` | `nota-de-subempenho` (linhas 275–283, 437–438) |

`relacao-de-subempenhos` junta `subempenhos` com `movimentacaoContabilEmpenho` para os valores do empenho (linhas 46–47, 229–242).

### Dados.contabilidade.v1.empenhoItem

Itens do empenho: `numero`, `descricao`, `quantidade`, `valorUnitario`, `valorTotal`, `empenho(numero, entidade.nome)`. Filtro `empenho.id = X` (`nota-de-empenho-com-itens-rj`, linhas 438–440; `nota-de-empenho-com-itens`, linha 810).

### Diárias

| Fonte | Campos | Filtros | Visto em |
|---|---|---|---|
| `diarias` | `id`, `data`, `finalidade`, `valor`, `numeroCadastro.numero`, `exercicio.ano`, `entidade.id`, `credor(nome, tipo, cpf/cnpj)`, `organograma(numero, descricao, organogramaPai)` | `id in`, `entidade.id in`, `data`, `exercicio.ano`, `numeroCadastro.numero` | `nota-de-diaria` (linhas 66–95) |
| `destinosDiarias` | `dataPartida`, `dataRetorno`, `valor`, `quantidade`, `valorTotal`, `municipioDestino(nome, uf)`, `diaria(id, numeroCadastro.numero, finalidade, credor.nome)` | `diaria.id in (...)`; ordenação `dataPartida asc` | `nota-de-diaria` (linhas 111–113), `demonstrativo-das-diarias-concedidas` (linha 106) |

Ligação com a despesa: `empenho.identificador = 'DIARIA'`; a diária vem de `empenho.diaria.id` ou, se 0, de `liquidacoesEmpenhos.diaria` (`demonstrativo-das-diarias-concedidas`, linhas 54 e 73–91). O catálogo mostra ainda `horaPartida`, `horaRetorno`, `municipioOrigem`, `atoConcessao`, `natureza`.

### Créditos adicionais e alterações orçamentárias

| Fonte | Campos | Filtros | Visto em |
|---|---|---|---|
| `creditosOrcamentarios` | `id`, `valor`, `finalidade`, `dataSancao`, `situacao`, `via`, `tipo`, `motivo`, `exercicio.ano`, `despesa(...)` | `id in (...)` (id vindo da tela) | `decreto-de-alteracoes-orcamentarias-rj` (linhas 114–140) |
| `creditoPropostaOrcamentaria` | `propostaOrcamentaria(id, titulo, situacao, dataSancao, atoAutorizativo(numero, dataSancao), atoAbertura(numero, dataSancao, tipo.descricao))`, `creditoOrcamentario(id, desconsideraLimite, ...)` | `creditoOrcamentario.exercicio.ano`, `creditoOrcamentario.dataSancao is not null`/entre datas, `creditoOrcamentario.despesa.entidade.id`, `propostaOrcamentaria.atoAbertura.id`, `creditoOrcamentario.via in`, `creditoOrcamentario.id = X` | `relatorio-de-alteracoes-orcamentarias-rj` (linhas 94–113) |
| `recursos.creditosOrcamentarios` | `recursoVinculo(valor, recurso(numero, descricao))`, `creditoOrcamentario(id, dataSancao, via, situacao, despesa(...))` | `creditoOrcamentario.exercicio.ano`, `creditoOrcamentario.despesa.id`, `recursoVinculo.recurso.id` | idem (linhas 140–153), `nota-de-empenho-rj` (linhas 356–360) |
| `origensCreditosOrcamentariosVinculos` | `id`, `valor`, `tipo`, `motivo`, `despesa(entidade)`, `creditoOrcamentario(...)`, `origemCreditoOrcamentarioExercicio.origemCreditoOrcamentario(id, descricao, enquadramento)` | `creditoOrcamentario.exercicio.ano`, `...enquadramento not in (...)` | idem (linhas 194–208) |
| `recursos.origensCreditosOrcamentarios` | `recursoVinculo(entidade, valor, recurso)`, `origemCreditoOrcamentarioVinculo(despesa(...), creditoOrcamentario(...), origemCreditoOrcamentarioExercicio(...))` | `origemCreditoOrcamentarioVinculo.creditoOrcamentario.exercicio.ano`, `...enquadramento in (...)`, `recursoVinculo.recurso.id` | idem (linhas 262–279) |
| `recursos.bloqueios` / `recursos.desbloqueios` | `recursoVinculo.valor`, `bloqueio.data` / `desbloqueio.data` | `bloqueio.despesa.id`, `bloqueio.entidade.id`, `bloqueio.exercicio.ano`, `recursoVinculo.recurso.id`, `bloqueio.data` | `nota-de-empenho-rj` (linhas 389–404; ver erro da linha 391) |
| `recursos.bloqueios` (mais campos) | `recursoVinculo(valor, recurso(id, numero))`, `bloqueio(id, data, finalidade, entidade(id, nome), despesa(numero, organograma(numero, descricao), funcao, subfuncao, programa, acao, natureza(numero)))`; **sem `numero` do bloqueio** | `bloqueio.estadoCadastro.prontoOuEmConversao = true`, `bloqueio.despesa.numero in`, `bloqueio.despesa.natureza.numero like`, `recursoVinculo.recurso.numero in ('...')` | 2026-12-03-porto-real-bloqueios-desbloqueios |
| `recursos.desbloqueios` (mais campos) | `recursoVinculo(valor, recurso(id))`, `desbloqueio(data, bloqueio(id))` | `desbloqueio.bloqueio.exercicio.ano`, `.entidade.id`, `.despesa.numero`, `.despesa.natureza.numero like`, `desbloqueio.estadoCadastro.prontoOuEmConversao`, `desbloqueio.data <=`. **Não filtra** `desbloqueio.bloqueio.estadoCadastro` (`licoes/2026-12-03-bloqueios-e-desbloqueios.md`) | idem |

Valores vistos:
- `via`: `ABERTURA_CREDITO_ADICIONAL_SUPLEMENTAR`, `_ESPECIAL`, `_EXTRAORDINARIO`, `REABERTURA_CREDITO_ADICIONAL_ESPECIAL`, `REABERTURA_CREDITO_ADICIONAL_EXTRAORDINARIO`, `REABERTURA_SUPLEMENTAR_CREDITO_ADICIONAL_ESPECIAL`, `REABERTURA_SUPLEMENTAR_CREDITO_ADICIONAL_EXTRAORDINARIO`, `REMANEJAMENTO_RECURSOS_ORCAMENTARIOS`, `TRANSPOSICAO_RECURSOS_ORCAMENTARIOS`, `TRANSFERENCIAS_RECURSOS_ORCAMENTARIOS`, `ALTERACAO_CLASSIFICATORIA` (`decreto-de-alteracoes-orcamentarias-rj`, linhas 6–23).
- `enquadramento` da origem: `ANULACAO_DOTACAO`, `RESERVA_CONTINGENCIA`, `EXCESSO_ARRECADACAO`, `SUPERAVIT_FINANCEIRO_EXERCICIO_ANTERIOR`, `RECURSOS_ORIUNDOS_CREDITO`, `OPERACAO_CREDITO` (`relatorio-de-alteracoes-orcamentarias-rj`, linhas 195, 239, 263). As duas primeiras reduzem outra dotação; as outras são fonte de recurso.
- `propostaOrcamentaria.situacao`: `SANCIONADA`, `PROPOSTA_CONCLUIDA`, `NO_LEGISLATIVO` (grep). Crédito vigente = `SANCIONADA` e `dataSancao <=` data de referência (`nota-de-empenho-rj`, linhas 366 e 382).
- `creditoOrcamentario.desconsideraLimite` (booleano): "não considerar para os limites de alterações" (`relatorio-de-alteracoes-orcamentarias-rj`, linhas 116–121).

### Arrecadação de receita (o que falta no Tesouraria)

| Fonte | Campos | Filtros | Visto em |
|---|---|---|---|
| `arrecadacoesOrcamentarias` | `id`, `origemIntegracao`, `exercicio.ano`, `entidade.id` | `exercicio.ano`, `data`, `entidade.id in`, `contaBancariaEntidade.id in`, `id in` | `relacao-de-arrecadacao` (linhas 81, 249–258) |
| `anulacoes.arrecadacoesOrcamentarias` | `origemIntegracao`, `anulacao(id)` | `anulacao.exercicio.ano`, `anulacao.data`, `anulacao.entidade.id`, `arrecadacao.id in` | idem (linhas 268–274) |
| `recursos.deducoes.anulacoes.arrecadacoes` | dedução anulada por recurso | `deducaoAnulacao.deducaoArrecadacao.receitaArrecadacao.arrecadacao.data` | idem (linhas 325–341) |
| `movimentacaoBalanceteMensalReceita` | `mes`, `valorRealizado`, `receita.natureza(numero, descricao, tipo, nivel)`, `naturezaNivel1..N(numero, descricao)`, `entidade` | `exercicio.ano`, `mes <= M`, `receita.natureza.numero in`, `entidade.id` | `relacao-de-arrecadacoes-mensais-rj` (linhas 70–90) |

- `origemIntegracao` (booleano) separa arrecadação que veio por integração (Tributos) da lançada à mão (`relacao-de-arrecadacao`, linhas 261 e 277).
- Arrecadação extraorçamentária: `arrecadacoesExtraorcamentarias` com os mesmos `exercicio.ano` e `entidade.id` (linha 87).

### Comprovantes da liquidação

`comprovantesLiquidacoes` tem também `comprovanteVinculo.comprovante(numero, serie, data, valor, valorDesconto, valorLiquido, credor.nome, tipo(descricao, tipoPadrao))`. Nota fiscal: `comprovanteVinculo.comprovante.tipo.tipoPadrao = 'NOTA_FISCAL'` no critério (`relacao-de-liquidacoes-por-comprovante-fiscal-de-restos-a-pagar`, linhas 44–48; `relacao-de-empenho`, linha 198).

### Filtros de estado e de número

Em 56 fontes há filtro de `estadoCadastro` (grep). Formas vistas: `estadoCadastro.prontoOuEmConversao = true` (35), `estadoCadastro.pronto = true` (16), `estadoCadastro.estado = 'PRONTO'` (12), `estadoCadastro.estado in ('PRONTO','EM_CONVERSAO')` (6). Provável: tira documentos ainda em digitação ou em migração. `nota-de-empenho` (linha 172) e `nota-de-anulacao-de-empenho` (linha 156) só aplicam na emissão por parâmetros, não quando o sistema manda o `id`.

Número 0 ou nulo: `numeroCadastro.numero != 0` (16), `> 0` (6), `is not null` (7). Ver "Anulação e complemento de empenho".

## Relatórios fiscais (LRF, SICONFI, SIOPE, SIOPS)

### Os relatórios da LRF quase não consultam `Dados.*`: a fonte é um componente da Betha

**Visto no código:** dos 170 exemplos `rreo-anexo-*` e `rgf-anexo-*`, 136 têm `fontes_dados: []` na ficha. A fonte dinâmica só lê os parâmetros, monta a lista de entidades, chama um componente por ano (`importar "componente_rreo_anexo3_2026"`) e copia o resultado para o esquema. As únicas buscas diretas são:
- `Dados.suite.licenciamento.v1.entidades` ou `Dados.contabilidade.v1.entidades`, para a lista de ids de entidade;
- `Dados.contabilidade.v1.assinatura`, só nas versões antigas (antes de 2024).

O mapeamento de linha do demonstrativo para conta, natureza ou recurso fica **dentro do componente**, e nenhum componente está em `exemplos/`. Para saber qual conta entra em qual linha do RREO ou do RGF, é preciso abrir o componente no Studio (provável: pela lista de scripts/componentes, com Visualizar).

Visto em: `rreo-anexo-03-demonstrativo-da-receita-corrente-liquida-relatorio-2` (2026, linhas 22–46: só entidades e componente), `rreo-anexo-01-balanco-orcamentario-relatorio-5` (2026, linhas 113–124 e 1483–1497), `rgf-anexo-01-demonstrativo-da-despesa-com-pessoal-relatorio-5` (2026, linhas 60–140).

Os mesmos componentes servem às variantes Custom (`xlsx-anexo-*`, `custom-anexo-06-*`) e a um script da Custom (`custom-envio-de-alerta-de-limite-da-rcl`, linha 6).

#### Componentes e função de entrada (versão 2026)

| Demonstrativo | Componente (`importar "..."`) | Função chamada | Visto em |
|---|---|---|---|
| RREO 1 | `componente_rreo_anexo1_receitas_2026`, `..._receitas_intra_2026`, `..._despesas_2026` | `dadosAnexo1_BO_Receitas`, `dadosAnexo1_BO_ReceitasIntra`, `dadosAnexo1_BO_Despesas` | `rreo-anexo-01-...-relatorio-5`, 1483–1497 |
| RREO 2 | `componente_rreo_anexo2_2026` | `listaQuadroCompletoRelatorio` | `rreo-anexo-02-...-relatorio-4`, 83 |
| RREO 3 (RCL) | `componente_rreo_anexo3_2026` | `listaQuadroRelCompleto` | `rreo-anexo-03-...-relatorio-2`, 37–46 |
| RREO 4 | `componente_rreo_anexo4_2026` | `anexo4rreo` | `rreo-anexo-04-...-relatorio-6`, 362 |
| RREO 6 | `componente_rreo_anexo6_2026` | `dadosResultadoPrimarioNominal` | `rreo-anexo-06-...-relatorio-2`, 43–58 |
| RREO 7 | `componente_rreo_anexo7_2026` | `geraDadosAnexo7` | `rreo-anexo-07-...-relatorio-2`, 92–93 |
| RREO 8 (MDE) | `componente_rreo_anexo8_2026` | `dadosAnexo8MDE` | `rreo-anexo-08-...-relatorio-3`, 736–760 |
| RREO 9 | `componente_rreo_anexo9_2026` | `dadosAnexo9` | `rreo-anexo-09-...-relatorio-8`, 65 |
| RREO 10 | `componente_rreo_anexo10_2026` | `dadosAnexo10RREO` | `rreo-anexo-10-...-relatorio-2`, 50 |
| RREO 11 | `componente_rreo_anexo11_2026` | `dadosAnexo11` | `rreo-anexo-11-...-relatorio-7`, 135 |
| RREO 12 (ASPS) | `componente_rreo_anexo12_2026` | `dadosAnexo12RREO(params)` | `rreo-anexo-12-...-relatorio-8`, 409–425 |
| RREO 13 | `componente_rreo_anexo13_2026` | `geraDadosAnexo13` | `rreo-anexo-13-...-relatorio-8`, 238 |
| RREO 14 | `componente_rreo_anexo14_2026` + os componentes dos anexos 3, 4, 6, 7, 8, 10, 11 e 12 | `dadosAnexo14` + as funções acima | `rreo-anexo-14-...-relatorio-8`, 3–11, 224–734 |
| RGF 1 | `componente_rgf_anexo1_2026` ou `componente_rgf_anexo1_consorcio_2026` | `listaDadosRelatorio` | `rgf-anexo-01-...-relatorio-5`, 121–140 |
| RGF 2 | `componente_rgf_anexo2_2026` | `listaQuadroRelCompleto` | `rgf-anexo-02-...-relatorio-4`, 46 |
| RGF 3 | `componente_rgf_anexo3_2026` | `AN3RGF` | `rgf-anexo-03-...-relatorio-8`, 155–164 |
| RGF 4 | `componente_rgf_anexo4_2025` (não há fonte 2026 da Betha; a `xlsx-anexo-04-demonstrativo-das-operacoes-de-credito` usa `_2026`) | `componenteLrfRgfAnexo4` | `rgf-anexo-04-...-relatorio-6`, 100 |
| RGF 5 | `componente_rgf_anexo5_2026_executivo`, `..._legislativo`, `..._consorcio` | `listaDadosRelatorio` | `rgf-anexo-05-...-restos-a-pagar`, 616, 1074, 1267 |
| RGF 6 | componentes dos RGF 1, 2, 4 e 5 | as funções acima | `rgf-anexo-06-...-relatorio-7`, 161–329 |
| DCA I-C … I-G | `importar('componente.dca.anexo.ic_2025')`, `.id_`, `.ie_`, `.if_`, `.ig_` | `componenteAnexoIC(entidades, exercicio)`, `dadosAnexoIE(exercicio, consolidado, entidades)` (posicionais) | `anexo-i-c-...-relatorio-6`, 69–70; `anexo-i-e-...-relatorio-5`, 41–42 |

O retorno varia: lista de mapas (RREO 2, 3, RGF 1), mapa com chave `""` (RREO 1: `listaDadosAnexo1Despesa[""].listaDespesas`, linha 1485), mapa percorrido com `.each { a, b -> }` (RREO 8, linha 762) e mapa de quadros `MAP_QUADRO1…9` (RREO 12, linhas 427–436).

Os scripts de envio também são feitos de componentes por ano: `gerar-arquivo-siconfi-rreo-2026` (`componente_siconfi_rreo_anexoN_2026`), `-rgf-2026`, `-dca-2025` (`componente_siconfi_dca_ic_2025`…), `-msc-2026` (`betha.contabil.msc_2026`, `betha.contabil.msc.encerramento2025`), `siops-2026-gerar-arquivo` (`siops.apuracao.*_2026`), `prestacao-de-contas-siope-2026` (`siope.*_2026`).

### Dados.suite.licenciamento.v1.entidades (e Dados.contabilidade.v1.entidades)

Para que serve: montar a lista de ids de entidade que vai para o componente (consolidado ou individual) e separar os poderes.

| Campo | Uso | Visto em |
|---|---|---|
| `id` | lista de entidades | todos os RREO/RGF |
| `natureza.id` | **`1066` = Câmara (Legislativo)**. Executivo = `!= 1066` | `rgf-anexo-01-...-relatorio-5`, 71–79; `rgf-anexo-05-...-restos-a-pagar`, 544–572 |
| `rpps` | entidade é o RPPS. No RGF 1 de 2026, o RPPS entra no Legislativo e no Individual (`@CON-133046`) | `rgf-anexo-01-...-relatorio-5`, 74, 100–107 |
| `nome` | `utilitarios.encontraPrefeitura(nome)` / `encontraCamara(nome)` | `rgf-anexo-01-...-relatorio-5`, 86–87 |
| `municipio.estado.uf`, `municipio(nome, uf)` | UF e nome do município | `rgf-anexo-05-...-restos-a-pagar`, 525; `custom-envio-de-alerta-de-limite-da-rcl`, 10 |

Critério: `"id in ($entidadesLista)"` (individual) ou `"id > 0"` (todas). `Dados.contabilidade.v1.entidades` aparece nos RGF 2/3 e RREO 6/7 com o mesmo critério e campos `id, nome`, e `uf` (`rreo-anexo-01-...-relatorio-4`, 2023, linha 132).

Armadilhas:
- O RGF 3 de 2026 busca **todas** as entidades, sem filtro de parâmetro: `Dados.contabilidade.v1.entidades.busca(campos : "id")` (`rgf-anexo-03-...-relatorio-8`, linha 134).
- Quando um poder fica sem entidade, os exemplos põem `0` na lista para o `in (...)` não ficar vazio (`rgf-anexo-05-...-restos-a-pagar`, linhas 580–588; `rgf-anexo-01-...-relatorio-5`, 77–79 e 110–112).

### Dados.contabilidade.v1.movimentacaoBalanceteMensalDespesa (uso nos relatórios fiscais)

Para que serve: dotação, empenhado, liquidado e pago por despesa e mês. É a fonte dos relatórios fiscais feitos **sem** componente: limites de educação e saúde do RJ, SIOPS, SIOPE e DCA I-E até 2022.

Filtro (critério em texto):
- `exercicio.ano = $ano`
- `mes = $m` (um mês por busca) ou `mes < $m`
- `entidade.id = $id` ou `entidade.id in (...)`
- `despesa.funcao.numero = 12` (educação) ou `= 10` (saúde)
- `despesa.subfuncao.id in (...)`
- `despesa.natureza.numero not like '__71%'` (`_` é curinga de um caractere)

**Os valores são do mês, não acumulados** (provável, pelo uso): o SIOPS soma os meses com `for(mes in 1..mesParametro)` e uma busca por mês (`siops-despesas-municipais-com-saude-por-subfuncao`, linhas 122–127). O SIOPE faz igual (`relacao-de-despesas-do-siope`, linhas 78–95), e o DCA I-E de 2022 também, com `percorrer(1..12)` (`anexo-i-e-...-relatorio-6`, linhas 270–275).

| Campo | Uso | Visto em |
|---|---|---|
| `valorPrevisto`, `valorAlteracao` | dotação inicial e alterações; atualizada = soma das duas | siops-despesas-municipais-com-saude-por-subfuncao (236–237), relacao-de-despesas-do-siope (109) |
| `valorEmpenhado`, `valorLiquidado`, `valorPago` | execução do mês | idem; lrf-gastos-com-a-educacao-rj-2023 (240) |
| `valorBloqueado` | pedido no SIOPE | relacao-de-despesas-do-siope (87) |
| `mes`, `tipoRegistro`, `exercicio.ano`, `entidade(id, nome)` | — | siops-despesas-... (100–101) |
| `despesa.funcao.numero`, `despesa.subfuncao(id, numero, descricao)`, `despesa.natureza(id, numero)`, `despesa.acao(numero, descricao)`, `despesa.programa`, `despesa.organograma` | classificação | lrf-gastos-com-a-educacao-rj-2023 (240), relacao-de-despesas-do-siope (87) |
| `recurso(numero, descricao, superavitFinanceiro)` | fonte de recurso; `superavitFinanceiro` separa execução com superávit | lrf-gastos-com-a-educacao-rj-2023 (217–224, 240) |
| `empenho.natureza.numero` | **intra** = modalidade `91`: `natureza.numero.subTexto(2,2) == '91'` | anexo-i-e-...-relatorio-6 (286–297) |
| `despesa.marcadores`, `recurso.marcadores`, `empenho.marcadores` | texto com marcadores separados por vírgula; filtro `SIOPS` por regex | siops-despesas-... (200–225), relacao-de-despesas-do-siope (100–103) |
| `naturezaNivel1.id` … `naturezaNivel10.id` (ou `.numero`) | natureza em cada nível, para montar linhas sintéticas | siops-despesas-... (102, 134–188), relacao-de-despesas-do-siope (116–126) |

Armadilha: a ordem de prioridade dos marcadores muda de um exemplo para outro. O SIOPE lê empenho → recurso → despesa (`relacao-de-despesas-do-siope`, 100–103). O SIOPS lê o empenho ou o recurso conforme o parâmetro `p_considerarMarcador` na execução, e a despesa ou o recurso na dotação (`siops-despesas-...`, 200, 224–225).

### Dados.contabilidade.v1.movimentacaoBalanceteMensalReceita (uso fiscal)

Para que serve: previsão e arrecadação por natureza e mês (SIOPS receitas, metas de arrecadação).

Filtro: `exercicio.ano = $ano and mes <= $mes` (acumula até o mês), `entidade.id in (...)`, `receita.natureza.numero like '$n%'` com os zeros finais cortados (`siops-receitas-municipais`, linhas 117–140, com o trecho de natureza comentado; `metas-de-arrecadacao`, 260–282).

| Campo | Uso | Visto em |
|---|---|---|
| `valorPrevisto`, `valorAlteracao`, `valorRealizado` | previsão, alteração, arrecadado | siops-receitas-municipais (146, 180–186) |
| `deducaoExercicio.deducaoReceita(descricao, tipo)` | se vier preenchido, a linha é dedução. `tipo == "FUNDEB"` = dedução para o FUNDEB | siops-receitas-municipais (174–197) |
| `receita.natureza(numero, descricao, tipo, nivel)`, `naturezaNivel1..10(numero, descricao, tipo)` | classificação | siops-receitas-municipais (146), metas-de-arrecadacao (254–258) |
| `recurso(numero, descricao)`, `mes`, `entidade(id, nome)` | — | siops-receitas-municipais (146) |

### Dados.contabilidade.v1.recursos (código TCE do recurso)

Os relatórios do RJ traduzem o recurso para o código do TCE pelo campo adicional `recursos_tce`.

```groovy
recursosTCE = Dados.contabilidade.v1.recursos.busca(campos: "numero, camposAdicionais(padrao(recursos_tce))",
                                                    criterio: "superavitFinanceiro = false and configuracao.exercicios = $exercicio")
percorrer (recursosTCE) { r -> mapaRecursos[[numRecurso: r.numero]] = [numRecursoTCE: r.camposAdicionais?.padrao?.recursos_tce ?: r.numero] }
```

Visto em: `lrf-gastos-com-a-educacao-rj-2023` (linhas 138–144). Na versão `-ate-2021` falta `configuracao.exercicios` (linha 126); provável que traga recursos de todos os anos para o mesmo mapa. O mesmo campo aparece como `empenho.recursoVinculo.recurso.camposAdicionais.padrao.recursos_tce` em `pcg-deliberacao-285-modelo-12-*` (linha 102).

### Dados.contabilidade.v1.movimentacaoContabilEmpenho (limites, PCG do RJ)

Usada pelos quadros PCG (Deliberação 285) de educação, FUNDEB e saúde. Critério: `"exercicio.ano = $ano and empenho.exercicio = $ano and funcao.numero = 12"`. Repare em `empenho.exercicio` **sem** `.ano` (`pcg-deliberacao-285-modelo-12-*`, linha 102).

Campos: `valorEmpenhadoBruto`, `valorEmpenhadoAnulado`, `valorLiquidadoBruto`, `valorLiquidadoAnulado`, `valorBaixadoBruto`, `valorBaixadoAnulado`, `valorRetidoBruto`, `valorRetidoAnulado`, `empenho.despesa.subfuncao.numero`. Nesse exemplo, o **pago** = (baixado − anulado) + (retido − anulado) (linhas 108–111).

### Dados.contabilidade.v1.ldo.* e loa.* (validação SICONFI)

| Tema | Critério | Campos | Visto em |
|---|---|---|---|
| `ldo.despesas` / `ldo.receitas` | `ldo.exercicio.ano = $ano` | `natureza(numero), situacao` | relatorio-para-validacao-siconfi-ldo (26–28, 48–50) |
| `ldo.recursos.despesas` / `ldo.recursos.receitas` | `despesa.ldo.exercicio.ano` / `receita.ldo.exercicio.ano` | `recurso(numero)` | relatorio-para-validacao-siconfi-ldo (74–79) |
| `loa.despesas` / `loa.receitas` | `loa.exercicio.ano = $ano` | `natureza(numero)` | relatorio-para-validacao-siconfi-loa (33–35, 58–60) |
| `loa.recursosDespesas` / `loa.recursosReceitas` | `despesa.loa.exercicio.ano` / `receita.loa.exercicio.ano` | `detalhe.recurso.numero` | relatorio-para-validacao-siconfi-loa (81–87) |

Os nomes não seguem a mesma regra: na LDO é `ldo.recursos.despesas` (com ponto); na LOA é `loa.recursosDespesas` (junto) e o recurso fica em `detalhe.recurso`.

As tabelas oficiais da STN vêm do componente `siconfi_tabelas_AAAA`: `getListaReceitasSICONFI()`, `getListaDespesasSICONFI()`, `getListaRecursoSICONFI()`, `getListaCOSICONFI()` (`relatorio-para-validacao-siconfi-ldo`, linhas 2, 13–16).

### Dados.contabilidade.v1.programacaoFinanceiraReceitaLoa (metas de arrecadação)

Metas bimestrais/mensais de arrecadação (art. 13 da LRF). Critério `receita.loa.exercicio.ano = $ano`, `receita.entidade.id in (...)`, `receita.natureza.numero like '$n%'`. Campos `receita.id`, `receita.natureza(id, numero, descricao, nivel)`, `cronogramaMensal(mes, valorMensal)`, `cronogramaMensal.deducao.id`, `receita.entidade(id, nome)`. O realizado vem de `movimentacaoBalanceteMensalReceita`. Visto em: `metas-de-arrecadacao` (linhas 54–93, 254–260).

### Folha do SIOPE / FUNDEB: funcionarioFolhaSiope, funcionarioFolhaSiope2021, funcionarioEmpenhoContabil

Usadas em `conferencia-das-remuneracoes-pagas-com-recursos-do-fundeb`:
- `funcionarioFolhaSiope` e `funcionarioFolhaSiope2021` recebem o período em `parametros: ["exercicio": ano, "mes": m]`, sem critério (linhas 440, 463–464). O exemplo testa a fonte `2021` primeiro e cai para a outra se vier vazia (`@CON-53778`, linhas 440–460). Campos: `cpf, nome, matricula, exercicioReferencia, mesReferencia, valor, cargaHorariaSemanal, tipoCategoria, codigoCategoriaProfissional, codigoSegmentoAtuacao...`.
- `funcionarioEmpenhoContabil` é lida com **`.lista(...)`**, não com `.busca`. Critério com `empenho.estadoCadastro.prontoOuEmConversao = true`, `empenho.data >= X and empenho.data < Y`, `empenho.despesa.funcao.numero = 12` (linhas 136–148).

Esses campos trazem dados pessoais (CPF, nome). Na conferência, guarde só totais.

## Scripts

São as fontes que aparecem quase só em scripts (contagem: scripts × relatórios em que o tema aparece). Os campos abaixo estão em uso nos exemplos; não testei nenhum.

| Tema | Scripts / Relatórios | Uso |
|---|---|---|
| `Dados.contabilidade.v1.balanceteDinamico` | 182 / 11 | saldo por conta no período |
| `...balanceteDinamicoContaCorrente` | 159 / 7 | saldo por conta corrente |
| `...contaContabil` | 156 / 8 | contas do plano |
| `...parametroEscrituracao` | 116 / 20 | plano de contas ativo da entidade e do exercício |
| `...balanceteDinamicoContaCorrenteComSaldo` | 49 / 0 | igual ao anterior, só com saldo (saldos iniciais) |
| `...registroContabil` | 31 / 11 | lançamentos com conta corrente |
| `...configuracaoContaCorrenteMascarasContas` | 21 / 0 | máscaras de conta por configuração de conta corrente |
| `...configuracaoContaCorrenteComponentes` | 18 / 1 | componentes da conta corrente |
| `...parametroTransparencia`, `...dadoTransparencia` | 9 / 0 cada | controle do Transparência Fly |
| `...funcionarioContabil` | 8 / 0 | funcionários (SIOPE) |
| `...movimentacaoContabilDespesaNatureza` | 7 / 0 | despesa por natureza e mês (Transparência) |
| `...fase` | 3 / 0 | fases de encerramento |
| `...parametroIntegracaoAccessToken` | 2 / 0 | **chave de integração por entidade (segredo)** |
| `...relatorioTransparencia`, `...relatorioTransparenciaCloud` | 1 / 0 cada | relatórios publicados no Contas Públicas |
| `...fonteDadosDespesasRestosDesktopCSV` | 2 / 0 | De-Para desktop × cloud (fonte adicional) |
| `Dados.frotas.v1.controlesViagem` (`.rotas`), `Dados.monitorDfe.v1.nfs` | 2 / 0 | integrações Frotas e Monitor DF-e |

### `balanceteDinamico` e família (path params obrigatórios)

Todas recebem `parametros:` com o período e o plano:

```groovy
def param = [
        exercicio : exercicio ,
        entidadeId : entidade ,
        configuracaoPlanoContasId : idPlanoContas,
        dataInicial : dataInicial,
        dataFinal :  dataFinal
]
fonteBalancete.busca(campos: "...", criterio : criterioFonte, parametros : param , ordenacao : "conta.mascara asc")
```
Visto em: `1-inscricao-de-restos-a-pagar-do-exercicio-2024-parte-1-rj` (linhas 77–83, 98–99); `vdc-g4-...` (linhas 221–235).

- `balanceteDinamico`: `conta(id, mascara, mascaraFormatada, mascaraReduzida, mascaraReduzidaFormatada, descricao, tipo, nivel)`, `saldoAnterior`, `totalDebito`, `totalCredito`, `saldoAtual`, `contasSuperiores(mascara, descricao, tipo)`. No critério: `conta.tipo = 'A'`, `conta.mascara like '6221303*'`, `identificacao.tipo != 'E'`, `conta.descricao not like '(-)*'`.
- `balanceteDinamicoContaCorrente` e `...ComSaldo` (51 usos com o mesmo `campos`): `conta(id, mascara, mascaraFormatada)`, `contasCorrentes(contaCorrente(descricao, componentes(posicao, propriedade, valor), lote), saldoAtual)`, e às vezes `saldoAnterior`, `totalCredito`, `totalDebito`.
- `balanceteDinamicoContaCorrenteResumido`: `contasCorrentes(contaCorrente(lote, descricao), saldoAtual)`, `saldoAtual`, `conta(id, descricao, mascaraFormatada, mascaraReduzida)`, com `conta.id in (...)` em lotes de 20 (`vdc-g4-...`, linhas 253–258).

### Plano e configuração

- `parametroEscrituracao`: `busca(criterio: "entidade.id = ... and exercicio.ano = ...", campos: "configuracao.id", primeiro: true)?.configuracao?.id` dá o id do plano de contas (114 usos; nos arquivos de fase está dentro de `EncerramentoUtil.getPlanoContas`).
- `contaContabil`: `mascara, id, mascaraFormatada` (159 usos), `mascaraFormatadaReduzida`; em `csv-importar-plano-de-contas`, `id, mascara, descricao, tipo, nivel, dataVigenciaInicial, dataVigenciaFinal, funcao`. Critério `configuracao.id = $idPlanoContas and mascara in ('...')`.
- `configuracaoContaCorrenteMascarasContas`: `configuracao(lote, descricao), mascaraReduzida`, critério `configuracao.configuracao.id = ... and configuracao.exercicio.ano = ...`.
- `configuracaoContaCorrenteComponentes`: `id, componente(id, descricao), configuracao(id, lote, descricao), posicao`, critério `configuracao.lote in ('Gerencial','SIM-AM') and configuracao.descricao = 'Destinação de recurso'` (`vdc-g11-...`).
- `fase`: `campos: "id"`, critério `descricao = 'Inscrição de Saldos Iniciais (Saldos Remanescentes do Exercício Anterior)' and exercicio.ano = ... and entidade.id = ... and tipo = 'SALDO_INICIAL' and configuracao.id = ...` (`conta-correntes-saldos-iniciais-siconfi-2024-sc`, linha 325).

### `registroContabil`

Usa `parametros:` (`[exercicio, entidadeId, configuracaoPlanoContasId]`, `dados-de-transferencias`, linha 166). Campos: `valor, data, tipo, identificacao, historico, documento(documentoEscrituracaoId, tipo, documentoOrigemId, tipoSubdocumento, subdocumentoOrigemId), registroContabilId, id, conta(mascara, id), exercicio(ano), entidade(id), contasCorrentes(componentes(posicao, propriedade, valor), lote, descricao, tipo, valor, chaveContaCorrente)` (`vdc-rj5-...`, `vdc-g10-...`, `vdc-g8-2025-...`).

### Transparência

- `parametroTransparencia` (Fly): `id, chaveAcesso, emailRetorno, entidade.cnpj`, `dataHoraUltimoEnvio`, `dataPrimeiroEnvioCloud`. Em `envio-de-relatorios-...-cloud` (linha 94) os campos são `context(entityId, databaseId), key, email`. Aceita `atualiza(parametros: [id: x], conteudo: dataHora)`. **Grava.**
- `dadoTransparencia`: `entidade.id, operacao ('INCLUSAO' ou exclusão), idDocumento, mapChaveExclusao (exercicio, codigo, numero, data, idEmpenho, idPagamento, ...), dataHoraAlteracao`, critério `tipoDocumento in ('EMPENHO')` e `dataHoraAlteracao <= 'AAAA-MM-DDThh:mm:ss'` (data **com** aspas e hora). Aceita `exclui()` (`dados-transparencia`, linhas 39–54).
- `movimentacaoContabilDespesaNatureza`: `id, exercicio.ano, entidade.id, mes, despesa(...), naturezaDespesaEmpenho(id,numero,descricao), naturezaDespesa(id,descricao,numero), valorOrcado, valorCreditoAlteracaoOrcamentaria, valorOrigemAlteracaoOrcamentaria, valorEmpenhado, valorEmpenhadoAteMes` (`5-gera-dados-movimentacao-despesa-natureza`, linhas 33–40).
- `relatorioTransparencia(Cloud)`: `entidade(codigoNatureza, cnpj, id, nome), nomeRelatorio, urlDocumento, metadado, protocoloExecucao`.

### Outras

- `funcionarioContabil.lista(campos: "id, matricula, cpf, nome")`: operação `lista` (não `busca`), lida como leitura (`prestacao-de-contas-siope-2026`, linha 2014).
- `parametroIntegracaoAccessToken`: `accessToken, integracaoSistemaDestino, id, entidade(id, nome)`, critério `integracaoSistemaDestino = 'CONTABILIDADE'` (`inserir-nfs-e-...`, linhas 118–120). Devolve a chave de integração do cliente: nunca imprimir.
- `fonteDadosDespesasRestosDesktopCSV`: `busca(campos:, criterio: "", parametros: [exercicio, entidadeId])`, campos `anoExercicioDespesa, idEntidadeDesktop, idDespesaDesktop, idEntidadeCloud, idDespesaOrcamentariaCloud, idRecursoDespesaCloud` (`buscar-dados-de-despesas-do-desktop-x-cloud-fonte-csv`, linhas 4–13).
- MSC e REINF: os scripts não consultam fonte própria. A MSC busca o balancete dentro dos componentes `betha.contabil.msc*`; o REINF usa os componentes `ctb.efd.reinf.*` e `Dados.contabilidade.v1.credores` (`efd-reinf-dirf-2025`, linhas 302–305: `id, nome, credorJuridica(pessoaJuridica(cnpj)), credorFisica(pessoaFisica(cpf)), tipo`).
