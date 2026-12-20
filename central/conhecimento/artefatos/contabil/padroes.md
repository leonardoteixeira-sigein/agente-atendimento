# Padrões que funcionam: Contábil

Resumo do estudo de 2026-11-29 sobre os exemplos válidos de `exemplos/contabil/`. Cada padrão cita onde foi visto (`exemplos/contabil/<slug>`, com linhas). As fontes e os campos estão em `fontes.md`. Nada daqui foi testado ainda numa demanda do agente.

**Antes de copiar um exemplo**, leia a seção "Erros e esquisitices" do tema: vários exemplos válidos têm defeitos que não devem ir para um relatório novo.

## Comece por aqui

1. **Saldos contábeis, uma entidade por vez.** `balanceteDinamico*`, `registroContabil` e `balanceteMensalContaCorrente` não filtram entidade nem exercício no critério. Eles recebem `parametros: [exercicio, entidadeId, configuracaoPlanoContasId]`, e o plano vem de `parametroEscrituracao` por entidade e exercício. Consolidado = laço por entidade.
2. **O saldo vem com sinal:** positivo é devedor e negativo é credor. Passivo, PL e VPA vêm negativos. Some com o sinal e só tire o `abs()` na saída.
3. **`movimentacaoBalanceteMensalDespesa/Receita` traz o valor do mês.** "Até o mês" é soma; prefira uma busca com `mes >= X and mes <= Y`. Dotação atualizada = `valorPrevisto + valorAlteracao`.
4. **Execução num lugar só:** `movimentacaoContabilEmpenho` traz empenhado, liquidado, pago, retido e restos, com bruto e anulado (`tipoRegistro` 'EMPENHO'/'RESTO'). Pago = baixado + retido.
5. **Onde fica a retenção depende do exercício:** em `retencoes.liquidacoes` ou em `retencoes.pagamentos`, conforme `parametrosOrcamentarios.estagioEfetivacaoRetencao`.
6. **RREO, RGF e DCA:** a fonte é fina e a apuração está num componente da Betha por ano (`componente_rreo_anexo3_2026`). Para um relatório novo, chame o componente e trabalhe sobre o retorno; não refaça a apuração. O ano não está no slug: veja o `fonte_nome` da ficha.
7. **No Contábil, o parâmetro `exercicio` é o ano**, e não o id da LOA como no Tesouraria. Confira o tipo do parâmetro antes de copiar.
8. **Scripts:** cerca de 94 dos 486 gravam ou enviam dados (Service Layer, API de tela, componentes de envio, tribunais). Rode `python ferramentas/classificar.py`, corrigido em 2026-11-29 a partir deste estudo, e mesmo assim leia os `importar`: o classificador não lê o código dos componentes.
9. **Componentes:** a apuração e boa parte da lógica ficam em componentes. Veja `componentes.md`, com o índice de 385 componentes e o estudo dos 20 mais usados. Exemplos: `configuracoesCloud` devolve lista no `utilitarios_contabil_cloud` e mapa no `custom_utilitarios_formatacoes_contabil`; `setMsgError` envia para um webhook; a RCL do RGF 1 vem do RREO 3.

## Demonstrativos da Lei 4.320, DCASP, balancetes, razão e diário

### Padrão: parâmetros típicos dos demonstrativos

Nomes mais comuns nas fichas do tema: `p_exercicio` 68, `p_entidadeId` 64, `assinatura` 62, `p_consolidado` 59, `exercicio` 36, `consolidado` 30, `p_assinantes` 24, `entidade` 22, `p_tipoPeriodo` 19, `p_recurso` 16, `p_periodo_final` 15, `entidades` 14, `p_periodo`/`p_organograma` 11, `mes` 11, `p_periodo_inicial` 10. Nos relatórios por conta: `nivel`, `grupo`, `contaContabil`, `dataIni`/`dataFim` (razão e diário), `dataInicial`/`dataFinal` (balancete de verificação).

- **Exercício é o ano** nos demonstrativos: `p_exercicio = parametros.exercicio.valor` e depois `exercicio.ano = $p_exercicio` (`anexo-12-...-relatorio`, linha 24; `anexo-14`, linha 245; `livro-razao`, linha 8). Diferente do Tesouraria (id da LOA). Confira o tipo do parâmetro no relatório antes de copiar.
- O livro diário deduz o exercício da data final: `exercicio = Datas.ano(dataFinal)` (`livro-diario`, linha 34).
- `mes` aparece como número (`parametros.mes.valor`, `anexo-14`, linha 247) ou lista (`parametros.mes.selecionado.valor`, `anexo-15-...-relatorio`, linha 33; `anexo-19`, linha 13). Depende do tipo do parâmetro.
- Tipo de período: `p_tipoPeriodo == "A"` (anual) força meses 1..12 (`anexo-01-...`, linhas 220–226; `anexo-13-...-rj`, linhas 554–560).
- Coluna da despesa: `p_liquidada` = `"E"` empenhado, `"L"` liquidado, `"P"` pago (`anexo-01-...`, linhas 580–584; `anexo-02-...-relatorio`, linhas 309–313).
- Intra: `p_desconsideraIntra` (`"S"`, `"N"`, `"SEPARAR"`) no Anexo 1 (linha 207); `descIntra` (`"S"`/`"N"`) no BP (linha 254); `intraoffs` no DMPL (linha 15).
- Validação de mês: `if(p_periodo_inicial > 12 || p_periodo_final > 12){ suspender(...) }` e início > fim (`anexo-13-...-rj`, linhas 562–568).

### Padrão: entidades e consolidado

Lista de entidades e laço. `"id > 0"` traz todas.

```groovy
criterioEntidades = (p_consolidado == 'S' || (p_consolidado == 'N' && p_entidadeId == nulo)) ? "id > 0" : "id in (${p_entidadeId.join(',')})";
percorrer(Dados.contabilidade.v1.entidades.busca(campos:"id", criterio: criterioEntidades)){ e -> listaEntidades << e.id }
for(entidade in listaEntidades) {
  p_configPlanoContas = Dados.contabilidade.v1.parametroEscrituracao.busca(criterio: "entidade.id = $entidade and exercicio.ano = $p_exercicio",
                                                                           campos: "configuracao.id", primeiro: true).configuracao?.id?:0;
  // ... busca no balanceteDinamico com entidadeId: entidade ...
}
```

Visto em: `anexo-13-balanco-financeiro-rj` (linhas 574–575 e 1594–1602), `balancete-de-verificacao` (linhas 408–421, 481–492), `anexo-14` (linhas 272–282), `anexo-19` (linhas 4–9).

- No consolidado, os exemplos tiram o intra OFSS (`not like '????2*'`) porque as operações entre as entidades se anulam (`anexo-14`, linhas 275 e 341–343).
- Consolidar sem quebra por entidade: refazer o mapa com chave sem a entidade (`balancete-de-verificacao`, linhas 893–982, quando `p_quebra_entidade == "N"`).

### Padrão: mês em período (datas para o balancete)

```groovy
dataIni = Datas.data(exercicio, 1, 1).format("yyyy-MM-dd");
dataFin = (Datas.data(exercicio, mes, 1) + 1.mes - 1.dia).format("yyyy-MM-dd")          // anexo-15-...-relatorio, linhas 39–46
dataFinal = utilitarios.ultimoDiaMes(p_periodo_final, p_exercicio).formatar('yyyy-MM-dd') // anexo-13-...-rj, linha 571
```

- `utilitarios.ultimoDiaMes(mes, ano)` vem de `utilitarios_contabil_cloud` (16 usos). `anexo-19` (linhas 20–29) e `anexo-14` (linhas 264–270) escrevem a função à mão; não precisa.
- Balancete **mês a mês**: chamar a fonte uma vez por mês com `dataInicial`/`dataFinal` do mês. O movimento do mês sai de `saldoAtual - saldoAnterior` (no mês 1, só `saldoAtual`) (`quadro-demonstrativo-...`, linhas 175–186 e 227–231).

### Padrão: saldo anterior, débito, crédito, saldo atual e o "D/C"

As fontes já trazem os quatro valores. O relatório só formata:

```groovy
funcTipoSaldo = { saldo, masc ->
  masc = masc.esquerda(1);
  se (saldo < 0) { retornar 'C' }
  se (saldo > 0) { retornar 'D' }
  retornar (masc in ['1','3','5','7']) ? 'D' : 'C'     // saldo zero: natureza da classe
}
linha = [saldoAnt: item.saldoAnterior.abs(), tipoSaldoAnt: funcTipoSaldo(item.saldoAnterior, item.conta.mascara),
         debito: item.totalDebito, credito: item.totalCredito,
         saldoAtual: item.saldoAtual.abs(), tipoSaldoAtual: funcTipoSaldo(item.saldoAtual, item.conta.mascara)]
```

Resumo de `balancete-de-verificacao` (linhas 149–170, 795–806, 1073–1083). Some com sinal e só tire o `abs()` na saída: somar valores já em `abs()` erra a soma de saldos D e C.

- DMPL divide em colunas D e C pelo sinal: `saldoAnterior >= 0 ? débito : crédito` (`anexo-19`, linhas 133–136).
- Provável: `saldoAtual = saldoAnterior + totalDebito - totalCredito` (nenhum exemplo calcula assim; todos leem `saldoAtual` pronto).
- Arredonde ao somar: `Numeros.arredonda(valor, 2)` (`balancete-de-verificacao`, linhas 803–806).

### Padrão: nível e contas sintéticas

Duas formas nos exemplos:

1. **Busca até o nível**: `conta.nivel <= $nivel` no critério; cada sintética vem com seu total (`balancete-de-verificacao`, linhas 495–497; `anexo-15-...-relatorio`, linha 232).
2. **Busca só analíticas e sobe pelas `contasSuperiores`**: necessário com conta corrente, porque as contas correntes só existem na analítica.

```groovy
for(contas in item.contasSuperiores.findAll{c -> c.nivel < nivelFiltro}.sort{it.nivel}) {
  param = [idConta: contas.id, mascara: contas.mascaraReduzidaFormatada, descricaoConta: contas.descricao,
           nivel: contas.nivel, tipoConta: contas.tipo,
           saldoAnt: item.saldoAnterior, debito: item.totalDebito, credito: item.totalCredito, saldoAtual: item.saldoAtual]
  mapaBalVer = alimentaMap(param, mapaBalVer)       // soma na chave da sintética
}
```

Resumo de `balancete-de-verificacao` (linhas 580–596 e 686–700). A chave do mapa é `"$mascara$descricaoConta$idEntidade"` (linha 61).

- Linhas do BP e da DVP: `contaContabil` monta todas as contas do nível 2 ao `nivel` com saldo zero; o `balanceteDinamico` preenche. Assim aparecem as linhas sem movimento (`anexo-14`, linhas 337–371; `anexo-15-...-relatorio`, linhas 80–110).
- Nível máximo do plano: `utilitarios.getNivelPlanoContas(configPlanoContasId: configPlano)`; devolve `false` se o plano não tiver contas (`anexo-14`, linhas 328–332).
- Recuo da descrição por nível: `Caracteres.repetir("  ", Caracteres.tamanho(mascaraLimpa)) + descricao` (`anexo-14`, linhas 356 e 967).
- Total geral: soma só as contas do menor nível presente (`balancete-de-verificacao`, linhas 814–820 e 878–887).

### Padrão: filtro por grupo e por conta contábil

```groovy
// grupos (lista de máscaras): conta.mascara like 'X*' or ...
p_mascaraGrupo = grupoConta.unique().sort().collect{ g -> "conta.mascara like '${g}*'" }.join(" or ")
criterioGenerico += " and ($p_mascaraGrupo)"
```

Equivalente ao laço de `balancete-de-verificacao` (linhas 424–433, 498–500). Para contas escolhidas, o mesmo relatório consulta `contasContabeisExercicios`: se a conta é `ANALITICO`, usa `like 'mascara*'`; se é sintética, corta os zeros do fim antes do `*` (linhas 435–469). Lista de máscaras no `in`: `"mascara in ('${contasContabeis.join("','")}')"` (`livro-razao`, linha 64). `?` digitado pelo usuário vira `_` antes de `like ...%` (`livro-razao`, linha 69; `balancete-da-receita`, linha 345).

### Padrão: conta corrente (recurso, credor, superávit)

- Parâmetros encadeados: lote → conta corrente (`configuracao.id`) → componente → conteúdo. `balancete-de-verificacao` valida a ordem com `suspender` (linhas 267–273) e um `switch` sobre as combinações (linhas 324–358).
- Conteúdos no `in` precisam de aspas: `aux += "'$c'"` (linhas 391–398).
- Descrição do recurso: o balancete devolve só o número; o relatório busca `recursos` e troca (linhas 14–25, 1011–1017). Para credor, busca `credores` por CPF/CNPJ em lotes de 100 com `collate(100)` (linhas 27–56).
- Superávit financeiro no BP: `balanceteMensalContaCorrente` com `descricao = 'Indicador de superávit financeiro' or descricao = 'Destinação de recurso'` (`anexo-14`, linha 679).

### Padrão: livro diário

1. Plano de contas e `param` sem datas (`livro-diario`, linhas 45–50).
2. `registroContabil` com `data >= X and data <= Y` (linha 57).
3. Débito e crédito pelo `tipo`; agrupa por data + número de controle + documento:

```groovy
arrayLanc << [numControle: (rgc?.documento?.documentoEscrituracaoNumeroControle?:0),
              idDocumento: BaseCodec.padrao64().decodifica(rgc.documento.id).texto(),
              dataLanc: rgc.data, contaMasc: rgc.conta.mascaraFormatada, contaDesc: rgc.conta.descricao,
              historico: rgc.historico,
              valorDebito: ((rgc.tipo == "D") ? rgc.valor : 0.00), valorCredito: ((rgc.tipo == "C") ? rgc.valor : 0.00)]
// ...
arrayLanc = arrayLanc.groupBy{ it.subMap('dataLanc', 'numControle', 'idDocumento') }
                     .sort{ a, b -> a.key.dataLanc <=> b.key.dataLanc ?: a.key.numControle <=> b.key.numControle ?: a.key.idDocumento <=> b.key.idDocumento }
```

Visto em: `livro-diario` (linhas 62–89). Cada grupo vira uma linha com `listaLancamento` (lista) e `totalDebito`/`totalCredito` (`b.sum{it.valorDebito}`). A ordenação da busca está comentada (linha 58); a ordem é feita no Groovy.

### Padrão: razão (saldo inicial + lançamentos + saldo corrido)

1. Valida que as datas são do exercício e que as contas são do plano do exercício (`livro-razao`, linhas 18–24, 82–87).
2. **Saldo inicial**: `balanceteDinamico` no período, campo `saldoAnterior` (sem conta corrente; linhas 354–381). Com conta corrente: soma `valorDebito - valorCredito` do `balanceteMensalContaCorrente` até a véspera (linhas 203–233). Quando o período começa em 01/01, `razao-analitico-continuo` acrescenta `identificacao.tipo = 'I'` para não levar o movimento do dia 1 para o saldo inicial (linha 206).
3. **Lançamentos**: `registroContabil` (ou `contaCorrenteRegistroContabil`) com `identificacao.tipo != 'I'`, ordenados por máscara, data e documento no Groovy (linhas 391–393).
4. **Saldo corrido**: mapa por conta com `totalDebito`/`totalCredito`; a cada lançamento, `saldo = totalDebito - totalCredito`, `" D"` se > 0 (linhas 104–118).
5. Contas sem movimento no período entram só com o saldo inicial (linhas 468–482, comentário `CON-63813`).

Use `collate(200)` para listas de contas (linhas 184, 203, 362).

### Padrão: anexos orçamentários e balancetes da receita e da despesa

- Fonte: `movimentacaoBalanceteMensalReceita`/`Despesa`. Os anexos Betha fazem **uma busca por mês** (e por entidade): `for(newMes in p_periodo_inicial..p_periodo_final){ criterio + " and mes = $newMes" }` (`anexo-01-...`, linhas 253–257 e 562–568; `anexo-12-...-relatorio`, linhas 419–423). O `balancete-da-receita` faz uma busca só, com `mes >= 1 and mes <= $mesFim` (linhas 330–336), e o Custom `balancete-dinamico-da-despesa-rj` com `mes <= $mes_fim` (linha 125). Prefira uma busca com faixa de meses.
- Valor "no período" × "até o período": some tudo até `mesFim` e separe com `d.mes >= mes_ini ? valor : 0.0`:

```groovy
mapa[chave].valorEmpenhadoPeriodo    += d.mes >= mes_ini ? empenhado : 0.0
mapa[chave].valorEmpenhadoAtePeriodo += empenhado
mapa[chave].saldoDotacao             += previsto + alterado - empenhado
mapa[chave].empenhadoALiquidar       += empenhado - liquidado
mapa[chave].liquidadoAPagar          += liquidado - pago
```

Visto em: `balancete-dinamico-da-despesa-rj` (linhas 259–277). A chave junta entidade (0 no consolidado), organograma, natureza, programa, ação, recurso, função e subfunção (linhas 215–231).

- Categoria econômica pelos dígitos: receita `natureza.numero.subTexto(0,2)` em `11`…`19`, `21`…`29` (`anexo-01-...`, linhas 309–336); despesa pelo 1º dígito (`3` corrente, `4` capital, `9` reserva) (linhas 587–612). Reserva do RPPS: subfunção `997` (`anexo-12-...-relatorio`, linhas 687–700).
- Filtro por nível de recurso (`p_nivelRecurso` + conteúdo): monta um padrão `like` com `_` para os níveis não escolhidos, a partir de `niveisRecursos` (`balancete-da-despesa-rj`, linhas 117–157).

### Padrão: máscara e formatação de números

| Componente | Origem | Uso no tema |
|---|---|---|
| `utilitarios_contabil_cloud` | Betha (`Scripts.utilitarios_contabil_cloud.importar()` 255 usos; `importar "utilitarios_contabil_cloud"` 139 usos no Contábil) | `configuracoesCloud(ano)` (lista; `.find{it.configuracao == "NATUREZA_DESPESA"}`), `formatacaoMascara`, `formatarCampo`, `siaficIdentificacao()`, `getAssinatura`, `geraAssinaturaPorConfiguracao`, `ultimoDiaMes(mes, ano)`, `getPlanoContas(idEntidade, ano)`, `getNivelPlanoContas(configPlanoContasId: X)`, `nivelContasUf()`, `configRecursosSTN(ano)` |
| `custom_utilitarios_formatacoes_contabil` | Custom | `configuracoesCloud(ano)` (**mapa**; `configuracoesCloud[[configuracao: "RECURSO"]]`), `formatacaoMascara`, `formatarCampo`, `formatarCampoPadrao("CNPJ", x)` |
| `bth.contabil.utilitarios.auxiliar.cadastral` | Betha | `getRecursos(ano, "numero")`, `getRecursosNiveis(ano)`, `getNaturezasDespesa(ano)` (mapa por id → numero, descricao, nivel) |
| `bth.contabil.utilitarios.encerramento.inicio` | Betha | importado em `balancete-de-verificacao` (linha 3) e não usado nas linhas lidas |

```groovy
configuracoesOrcamentarias = utilitarios.configuracoesCloud(p_exercicio);
idNaturezaDespesa = configuracoesOrcamentarias.find{item -> item.configuracao == "NATUREZA_DESPESA"};
mascaraNaturezaDespesa = utilitarios.formatacaoMascara(idNaturezaDespesa);
numNatureza = utilitarios.formatarCampo(mascaraNaturezaDespesa, k.numNaturezaDespesa)
```

Visto em: `anexo-02-...-relatorio` (linhas 60–62, 318). Com o componente Custom: `componente_formatacoes.formatacaoMascara(configuracoesCloud[[configuracao: "RECURSO"]])` (`balancete-dinamico-da-despesa-rj`, linhas 160–164). Máscara da **conta contábil** com o componente Custom: `formatacaoMascara([id: configPlanoContas, configuracao: "PLANO_CONTAS"])` (`custom-comparando-saldos-do-balancete-dinamico`, linhas 31 e 44). Nos relatórios por conta, os exemplos Betha não formatam: usam `conta.mascaraFormatada`/`mascaraReduzidaFormatada` prontos.

### Padrão: assinaturas

- Betha: `listaAssinaturas = utilitarios.getAssinatura(codigoAssinatura, false, ordemAcertividadeAssinatura, ['NOTA','TODAS'])`, com `ordemAcertividadeAssinatura = [:]` declarado antes (`balancete-de-verificacao`, linhas 232 e 260–265; `anexo-01-...`, linhas 208–217). Mais antigo: `utilitarios.geraAssinaturaPorConfiguracao(codigoAssinatura)` (`livro-diario`, linha 41).
- Custom: busca direta `Dados.contabilidade.v1.assinatura.busca(campos: "assinante(nome, funcao, complemento), ordem", criterio: "grupoConfiguracaoAssinatura.id = $p_assinantes", ordenacao: "assinante.ordem asc")` (`balancete-dinamico-da-despesa-rj`, linha 104).
- No esquema: `listaAssinaturas: Esquema.lista(Esquema.objeto([nome, cpf, funcao, complemento]))` (`balancete-de-verificacao`, linhas 203–209). `livro-diario` declara `Esquema.objeto` sem `lista` (linha 20) para o mesmo dado.

### Erros e esquisitices dos exemplos (não copiar)

- `anexo-13-balanco-financeiro-rj` (Custom): `suspender("tipo: $tipo")` esquecido dentro de `getMapasRecursos` (linha 20), que é chamada na linha 818. Pela leitura, o relatório para na primeira volta se a configuração tiver recurso. Também importa `anexo13_saldos_exercicio_anterior_2024_teste` (linha 1), componente com "teste" no nome; a versão Betha importa `anexo13_saldos_exercicio_anterior_2024`. Não use este exemplo como base sem conferir.
- `livro-razao`, linha 299: lê `mapSaldosInicias[chaveSaldoIni].tipo`, mas o mapa guarda `tipoSaldoIni`. O tipo fica nulo e o saldo inicial do conta corrente pode entrar com o lado errado no saldo corrido.
- `livro-razao`, linha 51 (e `livro-razao-rj`): com início em 01/01, `dataSaldoInicial` = a própria data inicial, e o saldo inicial por conta corrente soma o movimento do dia 1. `razao-analitico-continuo` corrige com `identificacao.tipo = 'I'` (linha 206).
- `balancete-de-verificacao`, linhas 777–793: calcula `somaSaldoAnt` etc. a partir de variáveis globais (`mascara`, `saldoAnt`) que nunca são atualizadas no laço; o resultado não é usado. Linha 801: `nivel` = número de dígitos da máscara reduzida, não o nível real (use `conta.nivel`). Linha 1098: `println JSON.escrever(line)` em cada linha (log enorme).
- `anexo-14`, linhas 285–288: transforma a lista de entidades em texto e corta em 500 caracteres (`Caracteres.esquerda(""+lista, 500)`). Com muitas entidades, ids somem. Use `lista.join(',')`.
- `balancete-dinamico-da-despesa-rj`: a coluna `valorAlteracao` recebe `previsto + alterado` (linhas 261 e 306), ou seja, é a dotação atualizada com nome errado; `entidadeCNPJ` lê `d.despesa.entidade.cnpj` (linha 284), campo que não está no `campos` (pede `entidade(id,nome,cnpj)`, linha 141). A busca é escrita quebrada em linhas `Dados.` / `contabilidade.` / `v1.` (linhas 153–157), o que atrapalha o grep.
- `balancete-extraorcamentario-resumo`, linhas 58–62: ao juntar a mesma classificação, faz `+=` em `entidadeId`, `entidadeNome`, `recursoNumero` e `recursoDescricao`, concatenando textos.
- Anexos Betha com **uma busca por mês e por entidade** (`anexo-01-...`, `anexo-02-...-relatorio`, `anexo-12-...-relatorio`): 12 × N chamadas. Prefira `mes >= X and mes <= Y` numa busca só.
- `livro-razao`, linha 366: ordena o `balanceteDinamico` por `documento.id`, que não existe nessa fonte.
- `imprimir` deixados no código (`livro-razao`, linhas 73 e 494; `balancete-dinamico-da-despesa-rj`, linhas 99, 130–140, 210–211): tire antes de entregar.

## Execução da despesa e da receita

### Componentes importados (Contábil)

255 fontes importam `Scripts.utilitarios_contabil_cloud.importar()`; só 1 importa outro (`util_filtro_nivel_conteudo`). Funções mais chamadas (grep em todos os `fonte.groovy`): `formatarCampo` (787), `formatacaoMascara` (403), `formatacoesUtilitarias` (377), `configuracoesCloud` (192), `siaficIdentificacao` (186), `getAssinatura` (179), `geraAssinatura` (74), `geraAssinaturaPorConfiguracao` (61), `defineAssinatura` (54), `numeracaoDocumentosLotes` (31). O código do componente está em `exemplos/contabil/componente-utilitarios-contabil-cloud/`, e o estudo das funções, em `componentes.md`.

- `numeracaoDocumentosLotes(lista)` devolve um trecho de critério pronto para os números escolhidos; é usado assim: `criterio = "$numeros and exercicio.ano = $exercicio and entidade.id in ($entidade)"` (`nota-de-empenho`, linhas 165–166; `nota-de-diaria`, linha 80; `relacao-de-liquidacoes-pagas-e-a-pagar-rj`, linha 302). O campo usado dentro do trecho não aparece; provável `numeroCadastro.numero`.
- Assinatura por grupo escolhido no parâmetro: `utilitarios.geraAssinaturaPorConfiguracao(codigoAssinatura)` (`demonstrativo-das-diarias-concedidas`, linha 51). Pela palavra-chave do grupo: `getAssinatura(p_assinatura, ehCadastro, mapa, ['EMP', 'NOTA DE EMP', 'NOTA'])` + `defineAssinatura(linha, mapa, mostraLog)` antes do `inserirLinha` (`nota-de-empenho`, linhas 444–449 e 835–837).

### Padrão: emissão pela tela × pelo Studio (Contábil)

Mesma ideia do Tesouraria (`parametros.id`, primeiro valor 0 = emitido à mão). Nomes no Contábil: `id` + `numerosEmpenhos` + `p_exercicio` + `p_entidade` + `dataInicial`/`dataFinal` (`nota-de-empenho`), `id` + `numerosDiarias` (`nota-de-diaria`), `id` + `numerosAnulacoes` (`nota-de-anulacao-de-empenho`), `idEmpenho` (`relacao-de-empenhos-rj`), `id` + `liquidacao` + `liqInicial`/`liqFinal` (`nota-de-liquidacao-rj`). Na emissão à mão, sem número nem período, a Betha suspende:

```groovy
if(numerosEmpenhos == nulo && (dataInicial == nulo || dataFinal == nulo) && Integer.valueOf(listaIdsEmpenhos[0]) == 0) {
  suspender("Para emissão deste relatório deve ser informado um intervalo de datas ou o número de um ou mais empenhos!");
}
```

Visto em: `nota-de-empenho` (linhas 96–98). `movimentacao-de-empenhos-rj` faz o mesmo com `isAmbiente` (linhas 6–7 e 59–61).

### Padrão: nota de empenho

Uma linha por empenho. Passos em `nota-de-empenho` (B):
1. Empenhos por `id in` ou por número/período + `estadoCadastro.prontoOuEmConversao = true` (linhas 161–184).
2. Em lotes de 50 ids: anulações (`anulacoes.empenhos`), pagamentos (`pagamentosEmpenhos`), retenções da liquidação (`retencoes.liquidacoes` por `liquidacao.empenho.id`), recurso por exercício (`recursosEmpenhosExercicios`) (linhas 265–433).
3. Dotação: `balanceteOrcamentarioDespesaAnual` agrupada por `exercicioLoa` e recurso (linhas 297–326).
4. Por empenho: empenhos anteriores na mesma dotação (`balanceteAnualEmpenhos`), complementos, endereço, conta, telefone, contrato (Contratos/Compras), assinantes.

Valores calculados (linhas 529–535 e 766):

```groovy
valorEmpenhos += vlComplemento                                   // emitido + complementos
totalA  = valorDotacaoAtualizada                                 // valorPrevisto + valorAlteracao
totalB  = (valorEmpenhosAnteriores + valorEmpenhos) - valorAnulacaoEmpenho
totalAB = totalA - totalB                                        // saldo da dotação após o empenho
totalGeralEmpenho = valorEmpenhos - valorAnulacaoEmpenho
valorTotalAPagar  = valorEmpenho - (valorTotalPago + valorTotalRetencao)
```

- Conta do credor: a do empenho (`contaBancariaCredor`, se `id.contaId`); senão a padrão do credor (`contasBancariasCredores`, `credor.id = X and padrao = true`) (linhas 561–603).
- `tipoConta`: `CORRENTE`, `POUPANCA`, `SALARIO` (linhas 568–577). Credor `tipo == "FISICA"` → CPF; senão CNPJ (linhas 453–459).
- Fonte do recurso no texto: `recurso.tipo == "ORDINARIO"` → "Ordinário"; senão "Vinculado" (linhas 644–648). Superávit: prefixo `(SF) - ` (linha 426).

A versão Custom (`nota-de-empenho-rj`) é mais simples: lê processo e contrato de campos adicionais e calcula o saldo da dotação na data (próximo padrão).

### Padrão: saldo da dotação na data do empenho

`nota-de-empenho-rj` (C), linhas 319–412, para a dotação (`despesa.id`) e o recurso do empenho:

```groovy
saldoDotacao = dotacao_inicial      // loa.recursosDespesas: detalhe.valor
             - total_empenhos       // empenhos: data <= dataEmp and numeroCadastro.numero < numeroEmp
             + total_anl_empenhos   // anulacoes.empenhos: anulacao.data < dataEmp
             + total_alteracoes     // recursos.creditosOrcamentarios: SANCIONADA e dataSancao <= dataEmp
             - total_origens        // recursos.origensCreditosOrcamentarios: idem (redução)
             - total_bloqueios      // recursos.bloqueios: bloqueio.data < dataEmp
             + total_desbloqueios   // recursos.desbloqueios: desbloqueio.data < dataEmp
```

A situação da proposta vem de `creditoPropostaOrcamentaria.busca(criterio: "creditoOrcamentario.id = $id", campos: "propostaOrcamentaria.situacao", primeiro: true)` (linha 363). A Betha faz a mesma conta de outro jeito: dotação atualizada de `balanceteOrcamentarioDespesaAnual` menos empenhos anteriores de `balanceteAnualEmpenhos` (`nota-de-empenho`, linhas 297–326 e 503–533); ela não desconta bloqueios.

### Padrão: relação de empenhos (com restos)

Base: `movimentacaoContabilEmpenho`. A Custom busca primeiro os empenhos (para campos adicionais e filtro de contrato) e depois a movimentação por empenho até `dataMovimentacao <= data_mov`, somando num mapa por entidade + número + ano (`relacao-de-empenhos-rj`, linhas 165–482).

Cálculo da Custom (linhas 343–380), que junta exercício e restos:

```groovy
emitido   = valorEmpenhadoBruto + valorInscritoRestosPagarNaoProcessados + valorInscritoRestosPagarProcessados
anulado   = valorEmpenhadoAnulado + valorCanceladoRestosPagarNaoProcessados
          + valorCanceladoRestosPagarNaoProcessadosEmLiquidacao + valorCanceladoRestosPagarProcessados
liquidado = (valorLiquidadoBruto + valorInscritoRestosPagarProcessados) - (valorLiquidadoAnulado + valorCanceladoRestosPagarProcessados)
retido    = valorRetidoBruto - valorRetidoAnulado
baixa     = (valorBaixadoBruto + valorPagoRestosPagarNaoProcessados + valorPagoRestosPagarProcessados)
          - (valorBaixadoAnulado + valorPagoAnuladoRestosPagarNaoProcessados + valorPagoAnuladoRestosPagarProcessados)
se (e.exercicio.ano > e.empenho.exercicio.ano) { baixa = baixa - retido }   // em resto, o pago de restos já inclui o retido
pago = retido + baixa
empenhado = emitido - anulado;  aLiquidar = empenhado - liquidado
liquidadoAPagar = liquidado - pago;  empenhadoAPagar = empenhado - pago
```

A Betha (`relacao-de-empenho`, linhas 1211–1214) usa só `tipoRegistro = 'EMPENHO'`:

```groovy
saldoBaixado = valorBaixadoBruto + valorPagoRestosPagarProcessados + valorPagoRestosPagarNaoProcessados + valorRetidoBruto
saldoAnulado = valorBaixadoAnulado + valorPagoAnuladoRestosPagarProcessados + valorPagoAnuladoRestosPagarNaoProcessados + valorRetidoAnulado
saldoPagar   = (valorEmpenhadoBruto - valorEmpenhadoAnulado) - (saldoBaixado - saldoAnulado)
saldoLiquidar = (valorEmpenhadoBruto - valorEmpenhadoAnulado) - (valorLiquidadoBruto - valorLiquidadoAnulado)
```

Parâmetros típicos: Betha `numero`, `consolidado`, `entidade`, `credor`, `dataIni`, `dataFim`, `exercicio`, `p_quebra`/`p_segunda_quebra`/`p_terceira_quebra`, `recurso`, `natureza`, `organograma`, `funcao`, `subFuncao`, `programa`, `acao`, `nao_incluir_empenho_tipo`, `identificador`, `tipoData` (`EMISSAO`/movimentação), `especificacaoEmpenho`, `p_retencao_comprovante`, `ordena`; Custom `idEmpenho`, `data_ini`, `data_fim`, `data_mov`, `agrupador` (`O`, `R`, `A`, `C`, `P`, `AP`, `ND`, `NE`, `F`, `T`), `exibicao` (`L` = só a liquidar, `P` = só a pagar), `tipos`, `p_contratos`.

- **Emissão × movimentação** (`relacao-de-empenho`, linhas 972–1003): por emissão, filtra `empenhos.data` no período e `empenho.data` na movimentação; por movimentação, pega os ids em `balanceteDiarioEmpenhos` no período e filtra `dataMovimentacao` no período.
- Comprovantes e retenções por liquidação entram numa função à parte (`GET_COMPRO_RET`, linhas 155–260), que escolhe `retencoes.liquidacoes` ou `retencoes.pagamentos` pelo `estagioEfetivacaoRetencao` e ignora pagamentos com retenção anulada.
- Quadro-resumo por recurso como lista dentro de cada linha (`quadroResumido`, `relacao-de-empenhos-rj`, linhas 486–508).

### Padrão: histórico de um empenho (movimentação documento a documento)

`movimentacao-de-empenhos-rj` (C) monta uma lista com empenho, em liquidação, liquidação, pagamento e as anulações, cada uma com data, origem, número, valor e documentos (comprovantes e retenções), e só no fim insere as linhas (linhas 87–410). Retenção da anulação de liquidação entra negativa (`valorTotalRetido -= ...`, linha 318). Baixas do pagamento por recurso: `recursos.pagamentos` com `pagamento.baixa(...)` e `recursoVinculo(recurso.numero, valor)` (linhas 235–251).

### Padrão: liquidações pagas e a pagar (saldo da liquidação)

`relacao-de-liquidacoes-pagas-e-a-pagar-rj` (C), linhas 306–482. Saldo de cada liquidação no período, buscando em lotes de 200 `liquidacao.id`:

```groovy
valorSaldo = liquidacao.valor
  - pagamentosVinculosLiquidacoes.valor               (pagamento.data no período)
  + anulacoes.vinculosPagamentosLiquidacoes.valor     (pagamentoLiquidacao.pagamento.data no período)
  - retencoes.liquidacoes.retencaoVinculo.valor       (liquidacao.data no período)
  - anulacoes.liquidacoesEmpenhos.anulacao.valor      (anulacao.data no período)
  + retencoes.anulacoes.liquidacoes.retencaoVinculo.valor
```

Provável: com retenção na liquidação, o pagamento cobre só o líquido; por isso o retido sai do saldo junto com o pago. Parâmetros: `especificacaoLiquida`, `dataIni`, `dataFim`, `exercicioEmp`, `consolidado`, `entidade`, `numerosLiq`, `despesa`, `recurso`, `credor`, `natureza`, `organograma`, `funcao`, `subfuncao`, `programa`, `acao`, `marcador`, `assinatura`, `p_nivelOrganograma`, `p_nivelAcao`, `pListasApenasPagos`.

`nota-de-liquidacao-rj` (C) calcula o saldo do empenho **antes** da liquidação: empenho − anulações anteriores (`anulacao.data <` data da liquidação) − liquidações anteriores (`data <` ou mesma data com número menor) + anulações dessas liquidações (linhas 389–433).

### Padrão: restos a pagar

`relacao-de-resto-a-pagar` (B), com `balanceteRestosDiario` somado por empenho (linhas 652–890) e valores por tipo de resto (linhas 943–1021). Parâmetros: `entidades`, `dataFinal`, `anoOrigemResto` (lista em texto, `"2023,2024"`), `numeroOrigemResto`, `recurso`, `credor`, `natureza`, `listagem` (`A_LIQUIDAR`, `LIQUIDADOS`, `A_PAGAR`, `PAGOS`, `CANCELADOS`, `TODOS`), `organNum`, `tipoResto` (`PROCESSADOS`, `NAOPROCESSADOS` ou vazio), `tipoEmpenho`, `acao`, `funcao`, `subFuncao`, quebras.

```groovy
inscrito  = inscritoNaoProcessados + inscritoNaoProcessadosEmLiquidacao + inscritoProcessados
cancelado = canceladoNaoProcessados + canceladoNaoProcessadosEmLiquidacao + canceladoProcessados
liquidado = liquidadoBruto - liquidadoAnulado                 // liquidação de não processados no ano
pago      = (pagoNaoProc - pagoAnuladoNaoProc) + (pagoProc - pagoAnuladoProc)
          + (canceladoNaoProcessados.abs() == retidoAnulado ? retidoAnulado : 0.0)
saldo     = inscrito - (cancelado + pago)
aLiquidar = (inscritoNaoProc + inscritoProc) - (liquidado + inscritoProc + canceladoNaoProc)
```

Linhas 945–1021. O ajuste com `retidoAnulado` não tem explicação no código (comentários citam tickets).

**Cancelamento de restos** (`relacao-de-cancelamento-de-resto-a-pagar-rj`, C): empenhos com movimento de resto no período (`movimentacaoContabilEmpenho`, `tipoRegistro = 'RESTO'`, linha 452/714) → saldos em `balanceteRestosDiario` → histórico: não processados em `anulacoes.empenhos` com `cancelamentoResto = true` e sem `cancelamentoConcomitante`; processados em `anulacoes.liquidacoesEmpenhos` com `restoPagar = true`, valor menos a retenção anulada (linhas 881–930). Parâmetro `emitirPor`: `RESTOS`, `PROCESSADOS`, `NAO_PROCESSADOS` (linhas 455–466).

### Padrão: troca de configuração de recursos entre exercícios

Quando o plano de recursos do ano do relatório é outro que o do ano do empenho, os exemplos detectam pela configuração e usam o recurso do exercício atual (`recursosEmpenhosExercicios`) e a máscara certa por ano:

```groovy
configAtual = utilitarios.configuracoesCloud(Datas.ano(dataFim))
configEmp   = utilitarios.configuracoesCloud(exercicio ?: Datas.ano(dataInicio))
hasTrocaConfiguracao = configAtual.find{ it.configuracao == "RECURSO" }.id != configEmp.find{ it.configuracao == "RECURSO" }.id
```

Visto em: `relacao-de-pagamento-de-empenho` (linhas 72–80, 170–190), `relacao-de-resto-a-pagar` (linhas 200–210 e 656–668: troca `recurso.` por `recursoEmpenho.` no critério), `relacao-de-liquidacoes-pagas-e-a-pagar-rj` (linhas 274–299).

### Padrão: relação de retenções e status do recolhimento

`relacao-analitica-de-retencoes` (B): `retencoes.liquidacoes` no período da liquidação, com filtros por `retencaoVinculo.retencaoExercicio.id in`/`not in`, e por retenção acha a despesa extra que a recolhe (`origensClassificacoesDespesasExtras`, `liquidacaoOrigem.id`, mesmo `retencao.id`). Status (linhas 197–211):
- sem despesa extra: "Não vinculado";
- despesa extra com `baixa.data` = 01/01/1800 ou `>= p_dataFim`: "A pagar";
- senão: "Pago".

Parâmetros: `p_consolidado`, `p_entidades`, `p_despesas`, `p_naturezas`, `p_tipoRecurso`, `p_recursos`, `p_organogramas`, `p_programas`, `p_acoes`, `p_funcoes`, `p_subfuncoes`, `p_credores`, `p_especTCE`, `p_naturezasIgnorar`, `p_recursosIgnorar`, `p_dataInicio`, `p_dataFim`, `p_retencao`, `p_retencoesIgnorar`, `p_situacao`.

### Padrão: extrato de consignações (saldo por retenção e recurso)

`extrato-de-retencoes-consignacoes-entradas-e-saidas` (C). Chave do saldo: entidade + descrição da retenção + número do recurso. Tudo desde 1º de janeiro; o que é anterior a `dataIni` vai para o saldo anterior, o resto vira linha.

| Movimento | Fonte | Sinal |
|---|---|---|
| saldo inicial | `recursosSaldosIniciaisExtras` (`tipoClassificacao == 'RETENCAO_EXTRA'`) | + |
| retenção | `recursos.retencoesVinculos` ligada à liquidação por `retencaoVinculo.id` | + |
| anulação de retenção | `retencoes.anulacoes.liquidacoes` | − |
| recolhimento | `recursos.classificacoesDespesasExtras` com `tipo == 'RETENCAO_EXTRA'`, por `despesaExtra.baixa.data` | − |
| anulação do recolhimento | `anulacoes.despesasExtras` | + |
| ajuste de recurso | `ajustesRecursos` com `categoria = 'RETENCAO'` | origem − / destino + |

Sempre ignora `retencao.pagamentoAntecipado == true` e só soma `retencao.tipo == 'EXTRAORCAMENTARIA'` (linhas 76–432). Parâmetros: `entidade`, `dataIni`, `dataFim`, `assinatura`, `retencoes`, `demonstrarOrcamentarias`, `mostraLog`.

### Padrão: despesas em aberto por vencimento

`liquidacoes-em-aberto-por-data-de-vencimento` (B) é a versão revisada de `despesas-em-aberto-por-data-de-vencimento` (B): busca só os campos necessários (comentário `CON-146039`, linhas 270–273) e filtra tudo por lotes de `liquidacao.id`/`empenho.id` em vez de trazer a entidade inteira. Passos:
1. Despesas extras não pagas por `dataVencimento` (`paga=false`, `situacao == 'FECHADA'`) e suas anulações, retenções e recursos.
2. `vencimentos` por `vencimento.data` no período (só os que têm liquidação).
3. Por lote de liquidações: retenções, anulações de retenção, anulações de liquidação, pagamentos.
4. Linha = parcela de vencimento − pago; retenção e anulação vão em colunas próprias.

Parâmetros: `entidade`, `dataInicial`, `dataFinal`, `credor`, `recurso`, `p_tipo`, `p_marcador`.

### Padrão: diárias concedidas

`demonstrativo-das-diarias-concedidas` (C): pagamentos de empenhos `identificador = 'DIARIA'` com empenho e pagamento no período → diária pelo empenho ou pela liquidação → destinos (`destinosDiarias`) → valor pago menos `valorAnulacaoBaixa` (linhas 54–153). `nota-de-diaria` (B) parte de `diarias` (por `id`, números ou período) e lista os destinos com `valorTotal` (linhas 66–130). Parâmetros: `dataInicial`, `dataFinal`, `credor`, `entidade`, `ordenarPor` (`numeroEmpenho`, `numeroDiaria`, `dataEmpenho`), `assinatura`.

### Padrão: créditos adicionais e decreto

- **Relação** (`relatorio-de-alteracoes-orcamentarias-rj`, C): propostas sancionadas no período (`creditoPropostaOrcamentaria`, `creditoOrcamentario.dataSancao`) → mapa por `creditoOrcamentario.id` com ato de abertura e lei → linhas "Adicionar" de `recursos.creditosOrcamentarios` (só créditos do mapa) → linhas "Subtrair" das origens. Origem que é dotação (`ANULACAO_DOTACAO`, `RESERVA_CONTINGENCIA`) sai de `origensCreditosOrcamentariosVinculos`; origem de recurso (`EXCESSO_ARRECADACAO`, `SUPERAVIT_...`, `RECURSOS_ORIUNDOS_CREDITO`) sai de `recursos.origensCreditosOrcamentarios` (linhas 94–279). Parâmetros: `p_entidade`, `p_dataInicial`, `p_dataFinal`, `p_exercicio`, `p_atoAbertura`, `p_recurso`, `p_tipoCredito` (`via`), `p_assinatura`, `p_origem`, `p_desconsideraLimite` (`NAO`, `APENAS`, outro = todos).
- **Decreto** (`decreto-de-alteracoes-orcamentarias-rj`, C): emitido pela tela, `id` é o do crédito (`creditosOrcamentarios`, `id in`); emitido à mão, filtra `propostaOrcamentaria.dataSancao` e o número do ato. Texto do tipo de crédito por `switch(via)` (linhas 6–23). Parâmetros: `id`, `consolidado`, `p_entidadeId`, `dataInicial`, `dataFinal`, `numeroAtoAbertura`, `agrupar`, `codigoAssinatura`.
- Formatação da dotação: `organograma(máscara).função(2).subfunção(3).programa(4).ação(4)` com `Caracteres.direita("00" + n, 2)` (`relatorio-de-alteracoes-orcamentarias-rj`, linhas 172–174).

### Padrão: bloqueios e desbloqueios com saldo (validado)

`[AGENTE] Fonte - Bloqueios e desbloqueios` (demanda 2026-12-03-porto-real-bloqueios-desbloqueios, conferida): primeiro soma os desbloqueios até a data final num mapa `"bloqueioId|recursoId"`, depois percorre `recursos.bloqueios` (uma linha por bloqueio × recurso) e calcula saldo = bloqueado − desbloqueado. Agrupar por organograma é um parâmetro estático `S`/`N`: a fonte manda `organograma` vazio quando é `N`, e o grupo do jrxml só imprime quando `agrupar = "S"`. A ordenação fica na fonte (organograma, data, id, recurso), sem `sortField`.

Parâmetros de lista do exercício (categoria **Geral**, filtro avançado com o `p_exercicio`, como em `_geral/licoes/2026-11-27-lista-dependente-de-outro-parametro.md`):

| Parâmetro | Fonte da lista | Valor / descrição | Caminho do filtro avançado |
|---|---|---|---|
| Despesa | **Caracter**, não lista: números separados por vírgula. A lista "Listagem de despesas orçamentárias" não busca pelo número digitado (`numero` é inteiro). Ver `_geral/licoes/2026-12-04-busca-digitada-em-lista-dinamica.md` | — | — |
| Recurso | Listagem de recursos, campo "Filtro" = `descricao` + `numero` (busca pelo número sem pontos) | `numero` / `numeroFormatado` + `descricao` | `configuracao.exercicios` |
| Natureza da despesa | Listagem de naturezas das despesas | `numero` / `numeroFormatado` + `descricao` | `configuracao.exercicios` |

```groovy
ano = parametros.p_exercicio?.valor
retornar Criterio.onde('configuracao.exercicios').igual(ano ? Long.valueOf("${ano}") : Datas.ano(Datas.hoje()), [delimitador: ""])
```

Natureza "começa com": `licoes/2026-12-03-bloqueios-e-desbloqueios.md`.

### Padrão: arrecadação com ou sem integração

`relacao-de-arrecadacao` (B): primeiro as ids das arrecadações e anulações do período que passam no filtro `p_integracao` (`S` = só integradas, `N` = só manuais), depois os valores por recurso em `recursos.receitas.arrecadacoes`, deduções e anulações (linhas 245–520). Emitida pela tela, `id` é da arrecadação e o exercício sai dela (linhas 81–90).

### Erros e esquisitices nos exemplos (não copie)

- `nota-de-empenho-rj`, linhas 391 e 403 (e mais 6 fontes, total de 8 ocorrências por grep: `nota-de-empenho-rio-das-flores`, `nota-de-empenho-com-itens-sus`, `versao-em-lote-nota-de-empenho-rj`, `situacao-da-despesa-rj`...): `bloqueio.despesa.numero = $empenhos.despesa.id` compara **número** com **id**. Os bloqueios quase nunca casam e o saldo da dotação sai sem descontá-los. 12 outras ocorrências usam o certo, `bloqueio.despesa.id = $empenhos.despesa.id`.
- `relacao-de-empenhos-rj`, linha 239: o filtro de recurso da movimentação usa `$recurso` (variável ainda não criada) em vez de `$recursos`. Linha 358: `e.valorBaixadoBruto?:0.0 + e.valorPagoRestosPagarNaoProcessados?:0.0` — o `?:` tem precedência menor que `+`; se o baixado não for zero, o pago de restos não processados é ignorado. Escreva `(a ?: 0.0) + (b ?: 0.0)`.
- `relacao-de-empenhos-rj`, linha 242: o parâmetro `despesa` filtra `despesa.numero` nos empenhos (linha 174) e `empenho.naturezaDespesa.id` na movimentação. Os dois critérios não batem.
- `nota-de-empenho`, linha 402: `mapaRetencoes = [:]` dentro do laço de lotes de 50; com mais de 50 empenhos, só o último lote tem retenções. Linha 828: insere `dataRegistro`, que não está no esquema. Linhas 154–158: `if(dataInicial != null || dataInicial != nulo)` é sempre verdadeiro.
- `nota-de-empenho-com-itens`, linha 807: busca os itens com `empenho.id in ($listaIdsEmpenhosAux)` (todos os empenhos emitidos) dentro do laço de cada empenho; cada nota mostra os itens de todas. A versão Custom faz certo (`empenho.id = $empenhos.id`, `nota-de-empenho-com-itens-rj`, linha 439).
- `nota-de-anulacao-de-empenho`, linha 160: `"id = ${idAnulacoes.join(",")}"` com mais de um id vira `id = 1,2`. Use `id in (...)`.
- `relacao-de-pagamento-de-empenho`, linha 242: `collectEntries` por `pagamento.id` guarda só a última liquidação de cada pagamento.
- `liquidacoes-em-aberto-por-data-de-vencimento`, linha 515: soma `pagamento.valorTotalPagamento` (o pagamento inteiro) como pago da liquidação; com um pagamento de várias liquidações, desconta demais. Use `pagamentosVinculosLiquidacoes.valor`. Linha 593: tira o pago total de **cada** parcela de vencimento.
- `despesas-em-aberto-por-data-de-vencimento`, linha 343: `pagamentosVinculosLiquidacoes.busca(...)` sem critério (traz o banco todo). Nas linhas 157–169, o laço das retenções de despesa extra testa `itemDespesasExtras.situacao` (não pedido) e sobrescreve o mapa inteiro.
- `relatorio-de-ordem-cronologica-de-empenhos-a-pagar`, linha 96: a anulação de pagamento é somada pelo `pagamento.id` inteiro, não pela parte da liquidação; num pagamento de várias liquidações, desconta demais. Uma busca por liquidação (N+1, linhas 65–97). Os erros de chave e entidade já listados no Tesouraria para a versão descontinuada valem aqui também.
- `relacao-analitica-de-retencoes`, linhas 97–111: `p_naturezasIgnorar` monta o mesmo `like` do filtro positivo (devia ser `not like`); "ignorar" acaba restringindo. Linha 245: compara `item.recursoTipo`, que nunca é preenchido; com `p_tipoRecurso` diferente de `TODOS`, nada sai.
- `relacao-de-cancelamento-de-resto-a-pagar-rj`, linha 915: tira de cada anulação de liquidação **todas** as retenções anuladas da liquidação (`anulacao.liquidacao.id`), não só as daquela anulação.
- `relatorio-de-alteracoes-orcamentarias-rj`, linha 239: lê `oC.origemCreditoOrcamentarioVinculo...enquadramento` numa fonte que já é o vínculo (o campo não existe ali e não foi pedido); linha 226 lê `oC.recursoVinculo.entidade.nome`, também não pedido.
- `demonstrativo-das-diarias-concedidas`, linhas 95–99 e 145: `collectEntries` guarda só uma anulação por pagamento, e o "valor do empenho" desconta anulação de **pagamento**. Linha 25: `listaAssinaturas` declarada como `Esquema.objeto`, mas recebe lista.
- `relacao-de-liquidacoes-pagas-e-a-pagar-rj`, linha 480: `pListasApenasPagos == "S"` mantém só as liquidações com saldo diferente de zero, o contrário do nome.
- `nota-de-liquidacao-rj`, linha 439: para `DIARIA`, pega o credor em `empenho.credor`; `nota-de-empenho-rj` (linha 231) usa `empenho.diaria.credor`. Confira qual é o certo antes de copiar.
- `movimentacao-de-empenhos-rj` e muitas Betha: cada busca dentro de `tentar { } tratar { imprimir ... }`. Se a busca falha, o relatório sai "Concluído" sem aquela parte. Prefira deixar o erro aparecer.
- `relacao-de-resto-a-pagar`, linha 804: `empenhadoBruto` soma `empenho.valor` a cada linha mensal do mesmo empenho; o campo fica errado (não é usado no cálculo do saldo).

## Relatórios fiscais (LRF, SICONFI, SIOPE, SIOPS)

### Padrão: fonte fina sobre componente da Betha (RREO, RGF, DCA)

Todos os RREO e RGF válidos seguem os mesmos passos:
1. Importar `utilitarios_contabil_cloud` e o componente do ano.
2. Ler os parâmetros.
3. Validar com `suspender`.
4. Montar `listaEntidade` (ver "Entidades e consolidação").
5. Montar as assinaturas.
6. Chamar o componente com parâmetros nomeados.
7. Copiar campo a campo para o esquema e chamar `inserirLinha` uma vez (relatório de uma linha só, com listas dentro).

```groovy
utilitarios = importar "utilitarios_contabil_cloud";
componente = importar "componente_rreo_anexo3_2026"
Dadoscomponente = componente.listaQuadroRelCompleto(
    exercicio: exercicio, consolidado: consolidado, listaEntidade: listaEntidade,
    mes: mes, assinatura: assinatura, buscaSTN: buscaSTN, modelo: "F");
percorrer(Dadoscomponente){ d ->
  valorReceita_Corrente_Liquida_prev = d.valorReceita_Corrente_Liquida_prev;
  // ... um campo por linha do demonstrativo
}
```

Visto em: `rreo-anexo-03-demonstrativo-da-receita-corrente-liquida-relatorio-2` (linhas 1, 37–135).

**Para um relatório fiscal novo** (provável, pelo que se vê): chame o componente oficial do ano e trabalhe sobre o retorno. Não refaça a apuração com `Dados.*`. Foi o que a Custom fez em `xlsx-anexo-02-...` e no script de alerta da RCL. Os nomes dos campos de retorno só aparecem na fonte que já usa o componente. Copie a lista de campos da fonte Betha do mesmo ano.

O argumento `modelo: "F"` aparece em 23 chamadas de 2025/2026 (RREO 1, 3, 6, 12, 14). O significado não aparece no código; provável que seja "fonte de relatório" em oposição ao arquivo SICONFI.

### Padrão: a versão por ano

**O sufixo `-relatorio-N` do slug não é o ano.** O ano está só no `fonte_nome` da ficha (ex.: `Fonte Dinamica2 - RREO 2026 / Anexo 1 ...`). A ordem dos `N` é arbitrária, e as versões sem ano no `fonte_nome` são as mais antigas (2018/2019, componentes sem sufixo, como `componente_rreo_anexo3`).

Versão de cada ano por anexo (para achar a mais recente):

| Anexo | 2026 | 2025 |
|---|---|---|
| RREO 1 | `rreo-anexo-01-balanco-orcamentario-relatorio-5` | `-relatorio-3` |
| RREO 2 | `rreo-anexo-02-...-relatorio-4` | `-relatorio-5` |
| RREO 3 | `rreo-anexo-03-...-relatorio-2` | `-relatorio-5` |
| RREO 4 | `rreo-anexo-04-...-relatorio-6` | `-relatorio-8` |
| RREO 6 | `rreo-anexo-06-...-relatorio-2` | `-relatorio-7` |
| RREO 7 | `rreo-anexo-07-...-relatorio-2` | `-relatorio-8` |
| RREO 8 | `rreo-anexo-08-...-relatorio-3` | `-relatorio-5` |
| RREO 9 | `rreo-anexo-09-...-relatorio-8` | `-relatorio` |
| RREO 10 | `rreo-anexo-10-...-relatorio-2` | `-relatorio-3` |
| RREO 11 | `rreo-anexo-11-...-relatorio-7` | sem sufixo |
| RREO 12 | `rreo-anexo-12-...-relatorio-8` | `-relatorio-5` |
| RREO 13 | `rreo-anexo-13-...-relatorio-8` | `-relatorio-6` |
| RREO 14 | `rreo-anexo-14-...-relatorio-8` | `-relatorio-6` |
| RGF 1 | `rgf-anexo-01-demonstrativo-da-despesa-com-pessoal-relatorio-5` | `-relatorio-4` |
| RGF 2 | `rgf-anexo-02-...-relatorio-4` | `-relatorio-5` |
| RGF 3 | `rgf-anexo-03-...-relatorio-8` | `-relatorio-5` |
| RGF 4 | só `xlsx-anexo-04-demonstrativo-das-operacoes-de-credito` (Custom) | `rgf-anexo-04-...-relatorio-6` |
| RGF 5 | `rgf-anexo-05-...-restos-a-pagar` (sem sufixo) | `-relatorio` |
| RGF 6 | `rgf-anexo-06-...-relatorio-7` | `-relatorio-3` |

Não há exemplo do RREO Anexo 5. Também não há exemplo dos anexos da LDO (metas fiscais, riscos fiscais, renúncia, margem de expansão); só `relatorio-para-validacao-siconfi-ldo`.

O que muda de um ano para o outro, visto nos diffs:
- **Quase sempre, só o nome do componente.** RREO 1 2025 → 2026: só as 3 linhas de `importar` mudam (`diff -relatorio-3 -relatorio-5`). RREO 3 2025 → 2026: só a linha 37. RREO 7 2025 e 2026 são idênticos (ver esquisitices).
- **Quando a norma muda, entram parâmetros e campos de esquema.** RREO 8 2025 → 2026: saem `superavitComplementacao`/`superavitPermitidoComplementacao` e a validação de matrículas com `ratearDespesas`; entram `disponibilidadeFinanceiraFundeb`, `disponibilidadeFinanceiraSalarioEducacao` e os campos `totalDespesasFundebETI*` e `indicadorFundeb15_2*` (`-relatorio-5` × `-relatorio-3`, linhas 14–55, 271–326). RREO 12 2025 → 2026: some a regra do quadro 4 no mês 12 (linhas 569–584).
- **Mudanças de estilo ao longo dos anos** (contagem em todos os RREO/RGF):

| Ano | Importação | Assinatura | Chamada do componente |
|---|---|---|---|
| sem ano / 2019 | `Scripts.componente_x.importar()` (14 de 2019) | busca direta em `Dados.contabilidade.v1.assinatura` | posicional: `listaDadosRelatorio(exercicio,mes,poder,...)` (`rgf-anexo-01-...-estados-df-e-municipios-relatorio-2`, 41–42) |
| 2020–2023 | `importar "componente_x_AAAA"` | `utilitarios.geraAssinatura(codigoAssinatura:, entidade:)` | nomeada |
| 2024–2026 | igual | `utilitarios.getAssinatura(codigo, false, [:], ['NOTA','TODAS'])` | nomeada, com `mostraLog` e `modelo: "F"` |

- **RGF 1** ganhou parâmetros com os anos: `poder` com `E-STN/L-STN/C-STN` e `CONSORCIO` (componente `_consorcio_AAAA` desde 2024), `emissao` `NO`/`ATE` com `mes_ini`, e `valorEmendasIndividuais`/`valorEmendasBancada`. Também passou a tratar o RPPS no poder Individual (`-relatorio-5` × `-estados-df-e-municipios-relatorio-2`).
- **RREO 13**: até 2024 a fonte só devolve cabeçalho e assinaturas (33 linhas, sem dados: `rreo-anexo-13-...-relatorio`). Desde 2025 tem componente e o parâmetro `fator_projecao` (`-relatorio-8`, linhas 229–243). O RGF 3 de 2018/2019 também é só cabeçalho.
- **Recursos da educação no RJ**: até 2021 usam os códigos antigos (`11120000`, `11130000`…); de 2022 em diante, a codificação nova da STN (`15401070`, `15400000`, `25401070`…). Em 2023 entram `15431070`/`15430000` (`lrf-gastos-com-a-educacao-rj-ate-2021`, linha 36 × `-2022` × `-2023`, linhas 36–62).

**Como fazer a versão de um ano novo** (provável, pelo que a Betha fez): copie a fonte do ano anterior e troque o sufixo de cada `importar`. Depois confira se o componente novo pede parâmetros novos: compare a fonte Betha do ano novo, quando já existir.

### Padrão: parâmetros e seus códigos

Os nomes **não são uniformes** entre os anexos. Sempre leia a fonte do anexo que vai copiar.

| Parâmetro | Como é lido | Valores vistos | Onde |
|---|---|---|---|
| `exercicio` | `parametros.exercicio.valor` (é o **ano**, usado direto em `exercicio - 1`) | — | todos; RREO 6 linha 5 |
| `consolidado` | `.selecionado?.valor` | `"S"`, `"N"`, `"S-STN"` | RREO 1, 2, 3, 8, 12, 14; RGF 2 |
| entidades | `parametros.entidade?.valor`, `parametros.entidades?.valor`, `parametros.entidadesLista?.valor` (texto `"1,2"`) | — | `entidadesLista` no RREO 1/9/14; `entidades` no RREO 12 e RGF 5; `entidade` nos demais |
| `poder` | `.selecionado.valor` | `EXECUTIVO`, `LEGISLATIVO`, `CONSOLIDADO`, `INDIVIDUAL`, `CONSORCIO`, `E-STN`, `L-STN`, `C-STN` | RGF 1, 5, 6 |
| `emissao` | `.selecionado?.valor` | `M`, `B`, `T`, `Q`, `S`, `A` (mês, bimestre, trimestre, quadrimestre, semestre, anual); no RGF 1: `NO` (no período) e `ATE` (até o mês) | RREO 1 (20–111), RGF 5 (593–605), RGF 1 (42, 114–118) |
| `periodo` | `.valor` (número) | 1..12 conforme `emissao` | RREO 1, 2, 8, 14; RGF 2, 5 |
| `tipoPeriodo` + `periodo` | — | mesmos códigos de `emissao` | RREO 11, 12 |
| `periodo` + `numeroperiodo` | `periodo.selecionado.valor` | `"quadrimestre"` ou outro (semestre) | RGF 3 (147–153), RREO 13 |
| `mes` | `.valor` ou `.selecionado.valor` | 1..12 | RREO 3 e 6 (`.valor`), RREO 7 e RGF 1 (`.selecionado.valor`) |
| assinatura | `parametros.assinatura?.valor`, `parametros.codigoAssinatura?.valor` ou `parametros.assinatura.selecionado?.valor` | id do grupo de assinatura | RREO 8/9/12 usam `codigoAssinatura`; RREO 13 usa `.selecionado` |
| manuais | `valorRCLManual`, `resultadoPrimarioLDO`, `resultadoNominalLDO`, `percentulal_leiOrgan` (com o erro de grafia), matrículas e superávits do RREO 8, `incentivos*` do RREO 9 | valores digitados | RGF 1, RREO 6, 11, 12, 14, 8, 9 |
| `segregacao`, `dotacao_por` | `.selecionado.valor` | — | RREO 4, 10, 14 |
| `transfConsorcio` | `.selecionado.valor` | o script de alerta passa `"SIM"` ("Modalidade 71") | RGF 1, RREO 8, 12, 14; `custom-envio-de-alerta-de-limite-da-rcl` linha 40 |

Armadilhas:
- O RGF 4 lê `consolidado` e `emissao` com `.valor`, sem `.selecionado` (`rgf-anexo-04-...-relatorio-6`, linhas 82–84). O tipo do parâmetro muda de um anexo para outro.
- A ficha não lista todos os parâmetros que o código lê. O RGF 1 de 2026 lê `mes_ini`, `valorRCLManual` e `valorEmendas*`, que não estão no `parametros:` da ficha, sempre com `?.` e valor padrão (linhas 21–25). O RREO 6 lê `resultadoPrimarioLDO` direto na chamada (linhas 55–56).

### Padrão: período (bimestre, quadrimestre, "até o mês", 12 meses)

Três jeitos aparecem:

1. **Lista dos meses do período + mês final** (RREO 1). `noMes` é a lista do período e `ateMes` o último mês:
```groovy
se(emissao == "B"){ periodoExtenso = "Bimestre"; se(periodo == 1){ noMes = [1, 2]; ateMes = 2; } ... }
se(emissao == "M"){ noMes = periodo > 12 ? 12 : periodo; ateMes = noMes; }
```
Visto em: `rreo-anexo-01-balanco-orcamentario-relatorio-5`, linhas 20–111 (um `se` aninhado por período; dá para trocar pela conta abaixo).

2. **Mês final = período × meses do tipo** (RGF 5, RREO 14, SIOPS). É o mais curto:
```groovy
mesesEmissao = emissao == "M" ? 1 : emissao == "B" ? 2 : emissao == "T" ? 3 : emissao == "Q" ? 4 : 6
mesParametro = periodo * mesesEmissao      // RREO 14, linhas 45–46
if(mes > 12){ mes = 12 }                    // RGF 5, linhas 603–605 (emissao "A" = 12)
```
Também em `siops-despesas-municipais-com-saude-por-subfuncao` (57–83) e `relacao-de-despesas-do-siope` (`mesFim = p_bimestre * 2`, linha 44).

3. **Só o mês** (12 meses móveis): RREO 3 (RCL) e RGF 1 passam `mes` e o componente devolve `mesano1..mesano12` e `listaQuadroAnterior` (`rreo-anexo-03-...-relatorio-2`, 49–61). O RREO 6 fixa `emissao = "M"` e usa `mes` (`-relatorio-2`, linhas 8–9).

Exercício anterior: `exercicioAnt = (exercicio - 1)` (RREO 6, linha 5). Com o balancete mensal (sem componente), o "até o mês" é feito somando os meses: `mes <= $mes` na receita (`siops-receitas-municipais`, 117–118) ou um laço `for(mes in 1..mesParametro)` com uma busca por mês na despesa (`siops-despesas-...`, 122–127).

Validação do período: `if(periodo > 12){ suspender(...) }` (RREO 2, 46–48); `mesInicio > mes` e `emissao`/`mes_ini` incoerentes (RGF 1, 32–34 e 114–118).

### Padrão: entidades e consolidação

```groovy
se(consolidado == "N" && entidadesLista != nulo){ criterioEntidades = "id in ($entidadesLista)" }
senao{ criterioEntidades = "id > 0 " }
listaEntidade = [];
percorrer(Dados.suite.licenciamento.v1.entidades.busca(campos:"id", criterio: criterioEntidades)){ e -> listaEntidade << e.id }
```

Visto em: `rreo-anexo-01-balanco-orcamentario-relatorio-5` (113–124), `rreo-anexo-08-...-relatorio-3` (48–61).

- **"Consolidado STN"** (`S-STN`): o RREO 3 passa `buscaSTN: true` ao componente (linha 9). O RREO 14 e o RGF 6 convertem para `"S"` antes de chamar os outros componentes: `consolidado: (consolidado == "S-STN" ? "S" : consolidado)` (RREO 14, 224–734). No RGF 6, `C/E/L-STN` vira `"S-STN"` para o RGF 2 (comentário nas linhas 199–207, uso na 212).
- **Poderes** (RGF 1, 5, 6): Legislativo = `natureza.id == 1066`. Executivo = o resto. No RGF 5 de 2026, o consolidado **exclui a Câmara** (`@CON-124694`, linha 556), e o executivo, o legislativo e o consórcio vão para componentes diferentes (linhas 616, 1074, 1267). No RGF 1 de 2026, o RPPS conta no Legislativo e, no Individual, é somado quando o usuário escolheu a Prefeitura ou a Câmara (linhas 74, 86–107).
- O RREO 1 também transforma a lista em texto: `Caracteres.esquerda(""+entidade, 500)` e tira os colchetes (linhas 126–129). O DCA I-C 2025 faz igual (linha 65). Com muitas entidades, o texto pode ser cortado; prefira `listaEntidade.join(",")`.

### Padrão: assinaturas (versão atual)

```groovy
criterioRegex = ['NOTA','TODAS']
ordemAcertividadeAssinatura = [:]
listaAssinaturas = utilitarios.getAssinatura(codigoAssinatura, false, ordemAcertividadeAssinatura, criterioRegex)
```

Visto em 70 fontes, todas de 2024 em diante, por exemplo `rreo-anexo-01-...-relatorio-5` (131–138) e `rreo-anexo-12-...-relatorio-8` (419–423). A forma anterior é `utilitarios.geraAssinatura(codigoAssinatura: x, entidade: (consolidado == "S" || ...) ? contextoExecucao.idEntidade : entidade)` (`rreo-anexo-01-...-relatorio-4`, linha 136).

Armadilha: `listaAssinaturas` está declarada como `Esquema.objeto([...])` em vários anexos (RREO 2, linhas 25–28; RGF 3) e como `Esquema.lista(Esquema.objeto(...))` em outros (RREO 1; SIOPS, linha 19). O valor é sempre uma lista. No relatório novo, use `Esquema.lista`.

### Padrão: demonstrativo composto (RREO 14, RGF 6)

O simplificado importa os componentes dos outros anexos do mesmo ano e chama cada um com `assinatura: "0"` e `mostraLog`. O RREO 14 de 2026 importa 9 componentes (linhas 3–11), calcula `mesParametro` uma vez (45–46) e passa a cada um o argumento que ele pede (`mes`, `mesParametro`, `periodo`/`emissao`, `tipoPeriodo`). O RGF 6 converte o `poder` em `consolidado` para o RGF 2 e o RGF 4 (linhas 212, 269). Para um quadro-resumo novo, siga esse caminho: um componente por anexo e um campo por linha do resumo.

### Padrão: personalização da Custom sobre o relatório da Betha

Três jeitos, todos marcados como próprios da Custom:
1. **Mesmo código, outro componente.** `custom-anexo-06-demonstrativo-dos-resultados-primario-e-nominal` difere da Betha 2026 só na linha 43 (`componente_rreo_anexo6_2026_custom`). `anexo-08-demonstrativo-...-mde-rj` difere só na linha 3 (`componente_rreo_anexo8_2026_rj`). A lógica alterada está no componente da Custom, fora do repositório.
2. **Cópia idêntica para outro layout.** `xlsx-anexo-01-balanco-orcamentario` = `rreo-anexo-01-...-relatorio-5`, byte a byte (`diff -q`). Provável que só o .jrxml mude, para exportar em XLSX.
3. **Pós-processar o retorno do componente.** `xlsx-anexo-02-demonstrativo-da-execucao-das-despesas-por-funcao-subfuncao` usa o mesmo componente do RREO 2, mas força todas as linhas oficiais, mesmo as zeradas. Para isso, monta uma tabela fixa `mapaFuncoes` (linhas 61–92) e `listaSubFuncoes` (`[descrição, função, subfunção]`, ordem do demonstrativo, linhas 94–262), e soma o retorno com `findAll`:
```groovy
listaSubFuncoes.eachWithIndex{ subF, i ->
  if(subF[0] == "Demais Subfunções"){
    dados = DadoscomponenteAnexo2.findAll{ it.numeroFuncao.toString() == subF[1] && it.descricaoSubFuncao == "DEMAIS SUBFUNÇÕES" && it.ehIntra == "1" } ?: []
  }else{
    dados = DadoscomponenteAnexo2.findAll{ it.numeroFuncao.toString() == subF[1] && it.numeroSubfuncao.toString() == subF[2] && it.ehIntra == "1" } ?: []
  }
  totalPrevisto = dados.sum{ it.totalPrevisto } ?: 0
  fonte.inserirLinha([ ordem: i, ... ])
}
```
Linhas 289–338 (`ehIntra == "1"`) e 341–386 (`ehIntra == "2"`). Provável que `"2"` seja intra-orçamentária.

### Padrão: tabela de máscara (relatório de limite sem componente: RJ)

`lrf-gastos-com-a-educacao-rj-2023` e `lrf-gastos-com-a-saude-rj` montam o demonstrativo com um mapa, uma entrada por linha. Cada linha leva listas de prefixos que precisam bater:

```groovy
mapaGastosEducacao[[conta:"1.1.10.1.1"]] = [conta:"1.1.10.1.1", descDespesa:"        Creche",
  recursos:["15401070","15411070", ...], recursosNao:["X"],
  elementosDespesas:[""], elementosDespesasNao:["X"],
  subFuncaoSim:["365"], subFuncaoNao:["X"], acao:["Creche","CRECHE"], acaoNao:[""],
  valorPrevisto: 0.0, valorAlteracao: 0.0, valorEmpenhado: 0.0, valorLiquidado: 0.0, valorPago: 0.0];
```

- A comparação é `Caracteres.esquerda(valor, prefixo.tamanho) == prefixo`. Assim `""` casa com tudo (prefixo de tamanho 0) e `"X"` serve de "nenhuma exclusão" (linhas 161–199).
- A `acao` é uma expressão regular sobre `despesa.acao.descricao` (linhas 200–216). Por isso Creche e Pré-escola se separam pelo **nome da ação**, e o resultado depende de como o cliente nomeia as ações.
- O primeiro caractere da conta escolhe a regra de superávit: quadro 2 = `superavitFinanceiro == false`, quadro 3 = `true` (linhas 217–224).
- O recurso é comparado pelo código TCE (`recursos_tce`) quando ele existe (linhas 172–177).
- Há uma "memória de cálculo" com os recursos e as subfunções que entraram em cada linha (`listaMemoriaCalculo`, linhas 323–370). É útil para conferir.

Os mesmos códigos de recurso FUNDEB aparecem em `pcg-deliberacao-285-modelo-12-*`, linhas 85–91: `154x1070` = 70% profissionais e `154x0000` = demais.

### Padrão: SIOPS/SIOPE pelo balancete mensal

- SIOPS despesas: função 10, uma busca por mês, natureza nos 10 níveis (`naturezaNivelN.id` traduzido por `utilitarioCadastral.getNaturezasDespesa(ano)` do componente `bth.contabil.utilitarios.auxiliar.cadastral`, linhas 3 e 95–96). Agrupa por marcador `SIOPS` + subfunção + natureza num mapa e zera os acumuladores a cada volta (linhas 270–275). Visto em `siops-despesas-municipais-com-saude-por-subfuncao`.
- SIOPS receitas: separa a dedução do FUNDEB das outras deduções pela `deducaoExercicio.deducaoReceita.tipo` (`siops-receitas-municipais`, 174–197).
- SIOPE: função 12, sem as modalidades 71/73/74 no critério (`relacao-de-despesas-do-siope`, linhas 79–81).
- Componente opcional dentro de `tentar { config = importar "siope.configuracao.estadual_2022" }` (`conferencia-das-remuneracoes-...-fundeb`, linhas 67–70).

### Padrão: usar o componente fiscal num script (alerta de limite)

`custom-envio-de-alerta-de-limite-da-rcl` chama `componente_rgf_anexo1_2025.listaDadosRelatorio(...)` com `poder: "E-STN"`, `emissao: "ATE"` e `mes: Datas.hoje().mes` (linhas 30–42). Lê `percentualDespesaTotalPessoal`, que vem **como texto formatado** (`"xx,xx%"`), e converte com `Numeros.numero(x.replace("%","").replace(',','.'))` (linha 45). Os limites do executivo municipal estão fixos no código: 48,6 / 51,3 / 54 (linhas 51–56). É um jeito de obter a % da DTP sem refazer o RGF 1.

### Padrão: validação SICONFI (LDO/LOA)

Compara os códigos cadastrados na LDO/LOA com as tabelas da STN do componente `siconfi_tabelas_AAAA`. Natureza da despesa pelos 6 primeiros dígitos, receita pelos 8, recurso pelos 4. O "CO" (código de acompanhamento) é `recurso.numero.subTexto(4,4)`. Devolve uma linha por código inválido ou uma linha de "sem inconsistências" (`relatorio-para-validacao-siconfi-ldo`, 25–137). A versão LOA escolhe a tabela pelo exercício (`siconfi_tabelas_2027` ou `_2026`, linhas 10–12).

### Erros e esquisitices que não devem ser copiados

- **Fonte de um ano usando o componente de outro.** `rreo-anexo-07-...-relatorio-8` diz "RREO 2025" no `fonte_nome`, mas importa `componente_rreo_anexo7_2026` (linha 92) e é idêntica à de 2026. `custom-envio-de-alerta-de-limite-da-rcl` usa `componente_rgf_anexo1_2025` fixo com `exercicio: Datas.hoje().ano` (linhas 6, 31). DCA I-F: dois exemplos importam `componente.dca.anexo.if_2024`. Sempre confira o sufixo do `importar` com o ano.
- **Log ligado em produção:** `mostraLog = true` nos RREO 7 de 2025 e 2026 (linha 47). Deixe `false`.
- **Linha duplicada:** `exercicio = parametros.exercicio.valor;` duas vezes (RREO 2 2026, linhas 35–36).
- **Comentário trocado:** em `xlsx-anexo-02-...`, os dois laços dizem "inserindo despesas intra-orçamentárias" (linhas 288 e 340), mas o primeiro é `ehIntra == "1"`. No mesmo laço, `percentualEmpenhado` é **somado** entre linhas (`dados.sum{it.percentualEmpenhado}`), o que não dá percentual certo quando há mais de uma linha. E `totalEmpenho` pega sempre `DadoscomponenteAnexo2[0]` (linhas 312–313).
- **Consolidado "N" sem entidade:** o RREO 2 cai para todas as entidades sem avisar (`consolidado == "S" || entidadesLista == nulo`, linha 72). O RREO 3 monta `id in (null)` (linha 27). Prefira `suspender` quando falta entidade, como fazem o RGF 1 (36–38) e o RGF 5 (528–531).
- **Condição sempre verdadeira:** `(p_periodo >= 1 || p_periodo < 12)` (`siops-receitas-municipais`, linha 57).
- **Parâmetro lido e não usado:** `p_consolidado` em `siops-despesas-...` (linha 31); a lista de entidades só depende de `p_entidadeId` (linha 45).
- **Código que pula linhas por causa de `continuar()`:** em `pcg-deliberacao-285-modelo-12-*`, os dois primeiros `se` terminam em `continuar()`, então o bloco "Outras Subfunções" (`mapaRelatorio[999]`) nunca recebe valor. Uma subfunção fora de 122/306/361/365/366/367 cai em `mapaRelatorio[subFuncao]` nulo (provável erro na execução, linhas 106–145). Além disso, a lista de recursos só usa a codificação nova quando `exercicio == 2025` (linhas 85–91); em 2026 volta aos códigos antigos.
- **Linhas com o mesmo filtro:** em `lrf-gastos-com-a-saude-rj`, "Pagos com Recursos do RPPS" e "do Tesouro" têm filtros idênticos (linhas 41–42). Provável que não separem nada.
- **Valores formatados como texto no esquema:** o RREO 12 entrega todos os números como `Esquema.caracter`, já formatados por `utilitarios_formata_texto_cloud.textReport([desc:, negrito:, numero:])` (linhas 5–30, 442–446). O Jasper não consegue somar esses campos. Num relatório novo, mande `Esquema.numero` e formate no .jrxml.
- **Erro de grafia que virou nome de parâmetro:** `percentulal_leiOrgan` (RREO 12 e 14). Se for reutilizar, mantenha o nome. Num parâmetro novo, não repita o erro.

---

### Incertezas (para quem revisar)

- Como a Betha apura cada linha do RREO 3 (RCL) e do RGF 1 (pessoal) está em `componentes.md`, com o código em `exemplos/contabil/componente-rreo-anexo3-2026/` e `componente-rgf-anexo1-2026/`. Os outros anexos estão listados lá só pelo nome.
- `modelo: "F"`, `buscaSTN` e os valores `ehIntra` "1"/"2" foram interpretados só pelo nome.
- "Valores do mês, não acumulados" no balancete mensal é inferência pelo uso (laços por mês). Em `lrf-gastos-com-a-educacao-rj-2023`, o empenhado vem só do mês escolhido (`mes = $mes`, linha 241), enquanto a dotação soma os meses anteriores (linhas 149, 226). O relatório parece mensal; confirmar numa execução.
- Os valores aceitos por `periodo` no RGF 3 e no RREO 13 (além de `"quadrimestre"`), por `segregacao` e por `dotacao_por` não aparecem no código.
- Os scripts SICONFI/MSC/SIOPE/SIOPS não foram lidos além dos `importar`.

## Scripts

### Os 486 scripts por finalidade

Pela leitura do código, cerca de **94 dos 486 scripts gravam ou enviam dados para fora**. A coluna do classificador abaixo é a de antes da correção de 2026-11-29. Naquela versão havia uns 90 falsos alarmes (`mapa.put(`) e pelo menos 32 falsos `so_leitura` (verbo HTTP na linha seguinte, gravação dentro de componente). Depois da correção, o classificador dá 146 `grava`. Mais 33 scripts só mandam notificação no `catch`.

| Grupo | Scripts | `grava` no classificador (antes) | Gravam de fato (leitura) |
|---|---|---|---|
| Encerramento e abertura de exercício (arquivos de fase) | 177 | 29 | 2 (1 com Google Chat no erro; `inicio-do-exercicio-2019`, provável) |
| Transparência (Fly, Cloud, Contas Públicas) | 76 | 37 | 7 |
| SICONFI (DCA, MSC, RGF, RREO e saldos de conta corrente) | 52 | 11 | 18 |
| VDC (verificações de consistência) | 51 | 18 | 0 |
| Gravações diversas (service layer, API de tela, plataforma, e-mail) | 44 | 38 | 44 |
| SIGFIS TCE-RJ | 19 | 0 | 0 |
| SIOPE e SIOPS | 16 | 4 | 0 |
| DIRF, EFD-REINF e eSocial | 14 | 6 | 4 (+1 incerto) |
| Consultas e utilidades | 13 | 0 | 1 (provável) |
| e-Sfinge TCE-SC | 9 | 8 | 8 |
| Portal do Gestor | 8 | 0 | 8 (provável) |
| Outros arquivos (CidadES, MANAD, consolidação, XML BALANCONT) | 7 | 3 | 2 |
| **Total** | **486** | **154** | **~94** |

Os 6 falsos `so_leitura` mais claros estavam entre as "consultas" pelo nome. Eu os contei em "Gravações diversas" (44 = 38 + 6).


### Padrão: script de fase de encerramento ou abertura (gera arquivos, não grava)

São 176 scripts com a mesma estrutura (Betha e cópias Custom `abertura-fase-*` e `encerramento-fase-*`): inscrição de restos a pagar, encerramento da receita e da despesa, apuração do resultado, saldos iniciais. O próprio script não grava. Ele devolve CSVs de lançamentos, itens e contas correntes, mais um `Metadados.json`. Pelo `idFase` e pelo `protocolo` no JSON, o provável é que a rotina de encerramento do Contábil importe esses arquivos depois.

- Parâmetros: sempre `parametros.entidade.valor`, `parametros.exercicio.valor`, `parametros.idFase.valor` (176 de 177). O protocolo vem de `contextoExecucao.idProtocolo`.
- Componentes: `importar 'bth.contabil.utilitarios.encerramento.inicio'` (`getPlanoContas`, `getConfigContaCorrente`, `getConfigContaCorrenteComponente`, `inverteTipoLancto`, `getRelacRecursos`), `importar 'bth.contabil.encerramentoinicio.gerar.arquivo'` (`arquivoLancamento`, `arquivoItem`, `arquivoContaCorrente`, `cabecalho*`, `escreverArquivo`, `*ArquivoNome`), `importar 'bth.contabil.utilitarios.escrever.json'`. Os de 2023 em diante usam também `bth.contabil.utilitarios.config.contabeis<ano>.getConfiguracoesContabeis`.
- Note a forma `importar 'x'`, sem parênteses. Um grep por `importar(` não acha esses usos.
- Fontes: `balanceteDinamico` e `balanceteDinamicoContaCorrente` (ou `...ComSaldo`), com `parametros: param` (ver `# PARA fontes.md`).

```groovy
def entidade = parametros.entidade.valor
def exercicio = parametros.exercicio.valor
def protocolo = contextoExecucao.idProtocolo
def idFase = parametros.idFase.valor
...
JSONutil = importar 'bth.contabil.utilitarios.escrever.json'
EncerramentoUtil = importar 'bth.contabil.utilitarios.encerramento.inicio'
ArquivoUtil =  importar 'bth.contabil.encerramentoinicio.gerar.arquivo'
```
Visto em: `1-inscricao-de-restos-a-pagar-do-exercicio-2024-parte-1-rj` (linhas 1–12).

**Lotes de 1000 por arquivo**: monta um array e fatia com `collate(1000)`. Cada fatia vira um arquivo no zip do resultado (176 scripts).

```groovy
for(itensArq in arrLancamentoItens.collate(1000)){
    count++
    arqItem = ArquivoUtil.arquivoItem(ArquivoUtil.itensArquivoNome(),count)
    ArquivoUtil.cabecalhoItens(arqItem.arquivo)
    metadados << [ arquivo : arqItem.nome, tipo : "ITENS"]
    for(item in itensArq) {
        ArquivoUtil.escreverArquivo([ elementos : item, arquivo : arqItem.arquivo ])
    }
    Resultado.arquivo(arqItem.arquivo)
}
```
Visto em: `1-inscricao-de-restos-a-pagar-do-exercicio-2024-parte-1-rj` (linhas 310–324).

O fim é sempre o `Metadados.json` (versão, lista de arquivos, contagens, exercício, plano de contas, fase, protocolo). Sem itens, o metadado vai vazio (linhas 368–375):

```groovy
arqJSON = Arquivo.novo('Metadados.json','txt')
arqJSON.escrever(JSON.escrever(ARRAY_JSON))
Resultado.arquivo(arqJSON)
```
Visto em: mesmo script (linhas 378–395).

Exceções no grupo:
- 28 dos 177 usam `try/catch`. 5 chamam `notifica.execucao` no `catch`.
- `1-inscricao-de-saldos-iniciais-remanescentes-do-exercicio-anterior-2023-parte-1-sc` manda POST a um webhook do Google Chat no `catch` (linhas 627–637). A mensagem leva o nome da entidade. A URL tem chave e token literais na linha 629.
- `inicio-do-exercicio-2019` não gera arquivo de fase: envia lotes ao service layer por componente (veja `# CLASSIFICADOR`).

### Padrão: SIGFIS TCE-RJ (orquestrador fino + componentes por ano)

São 18 scripts `tce-rj-sigfis-*` mais 1 da Custom (`pedro-c-checando-liquidacoes-do-sigfis`, que reproduz localmente uma função do componente para depurar). Toda a geração fica nos componentes `util_sigfis_arquivos_<ano>` e `util_sigfis_funcoes_<ano>` (e `util_sigfis_tabelas_2026`). Os de 2026 (funções e arquivos) estão em `exemplos/contabil/componente-util-sigfis-*-2026/` e foram estudados em `componentes.md`; `util_sigfis_dados_2026` e `util_sigfis_tabelas_2026` não foram extraídos. O script só lê os parâmetros, escolhe a lista de arquivos e chama o componente pelo nome. Nenhum grava.

```groovy
arquivosSIGFIS = importar("util_sigfis_arquivos_2026");
funcoesSIGFIS = importar("util_sigfis_funcoes_2026");
loa = parametros.exercicio.selecionado.valor
exercicio = Dados.contabilidade.v1.loa.busca(criterio: "id = $loa", campos: "exercicio.ano", primeiro:true).exercicio?.ano?:0
entidadeId = Numeros.numero(parametros.entidade.selecionado.valor)
arquivos = parametros.arquivos.selecionados.valor
mes = Numeros.numero(parametros.mes.selecionado.valor)
```
Visto em: `tce-rj-sigfis-informes-mensais-2026` (linhas 2–10).

- O parâmetro `exercicio` é a **LOA** (id). O ano sai de `Dados.contabilidade.v1.loa`. No `-orcamento-2026` o ano vem de `parametros.exercicio.selecionado.descricao` (linha 7).
- Mês 0 = abertura, 13 = encerramento. Cada um tem sua lista de arquivos (linhas 36–97).
- Chamada dinâmica: `arquivosSIGFIS["get${arq}"](exercicio, entidadeId, mes, codigoUnidadeGestora)` (linha 102). O componente devolve a lista de validações.
- Os arquivos entram no zip pelo componente. O script só dá o nome: `Resultado.nome('SIGFIS_INFORMES_MENSAIS_<UG>_<ano><mes>.zip')` (linhas 107 e 121).
- O código da UG vem do campo adicional "Unidade TCE" da entidade (`funcoesSIGFIS.getEntidadesById()`, linhas 14–15). Se estiver vazio, entra uma validação tipo `'E'` (linhas 26–34).
- Versão antiga (`tce-rj-sigfis-gerar-informes-mensais`, `-gerar-arquivos-do-orcamento`): componente `util_sigfis_arquivos` sem ano, um `se(dados[[id:"EMPENHO"]])` por arquivo, e `suspender` se algum devolver erro (linhas 13–93).

### Padrão: log de validações em HTML (`util.log`)

São 24 scripts (SIGFIS, MSC). As validações vão numa lista de mapas `tipoMsg/msg/sistema/link/solucao`. O HTML só é gerado quando há erro.

```groovy
if(listaValidacoes.size() > 0){
  logHtml = importar "util.log";
  parametrosHTML = [
    Entidade: [nome: 'Entidade', valor: entidadeId],
    Ano:      [nome: 'Exercício', valor: exercicio],
    Mes:      [nome: 'Mês', valor: mes],
    Assunto:  [nome: 'Assunto', valor: "SIGFIS - Informes Mensais"]
  ]
  logHtml.insereLogHtml(entidadeId, 'SIGFIS - Informes Mensais', listaValidacoes);
  logHtml.montaLogHtml('SIGFIS - Informes Mensais',parametrosHTML)
  logHtml.salvarHtml(nomeArquivo)
}
```
Visto em: `tce-rj-sigfis-informes-mensais-2026` (linhas 108–120), `gerar-arquivo-siconfi-msc-2026` (linhas 248–271). O provável é que `salvarHtml` ponha o HTML no resultado e não grave nada; o componente não está na base.

### Padrão: SICONFI (XBRL/XML por anexo)

São 34 geradores: DCA 2018–2025 (8), MSC 2019–2026 (8), RGF 2018–2026 (9) e RREO 2018–2026 (9). Todos só leem. Os 7 marcados `grava` (RREO 2021–2026, MSC 2022) são falso alarme por `.put(` de mapa.

- RREO/RGF/DCA: tudo dentro de `try{ ... }catch(msgError){ notifica }`. Um componente por anexo e ano (`componente_siconfi_rreo_anexo1_2026`, `..._contextos_2026` etc.) devolve "fatos". O script escreve o XBRL:

```groovy
componente = importar "componente_siconfi_rreo_contextos_2026";
dadosContexto = componente.dadosContexto(
  exercicio: exercicio,
  periodicidade: periodicidade,
  bimestre: bimestre,
  ultimoPeriodo: ultimoPeriodo,
  habitantes: habitantes,
  mostraLog: mostraLog);
```
Visto em: `gerar-arquivo-siconfi-rreo-2026` (linhas 164–171). O arquivo é `xml = Arquivo.novo('instancia_RREO.xml', 'xml', [indentar:'S'])` (linha 411), escrito com `escreverInicioElemento`, `escreverAtributo`, `escreverTexto` e `escreverFimElemento`, e devolvido com `Resultado.arquivo(xml)` (linha 532). DCA: `instancia_DCA.xml` (`gerar-arquivo-siconfi-dca-2025`, linha 90).

- Parâmetros do RREO: muitos opcionais com `?.valor?:null` ou `?:0` (notas por anexo, matrículas, incentivos) e listas com `.selecionado.valor` (linhas 3–40).
- Componente opcional: carrega com `tentar/tratar` e segue com `nulo`. É o "De x Para" estadual:

```groovy
getDexPara = {
  tentar{
    relacionamentoContas = importar "betha.contabil.msc.relacionado.contas.estadual2026";
  }tratar{
    relacionamentoContas = nulo
  }
  return relacionamentoContas
}
```
Visto em: `gerar-arquivo-siconfi-msc-2026` (linhas 18–25). No SIOPE a forma é a mesma, mas o `tratar` faz `suspender("O componente ... está faltando ...")` (`prestacao-de-contas-siope-2026`, linhas 92–98).

- MSC: o parâmetro `extensao` escolhe XML ou CSV. Há sempre um CSV de conferência (`csvLog`, linhas 74, 80–86, 241–242). O parâmetro `descarteEntid` tira entidades da consolidação (linhas 43–55). Mês 13 = matriz de encerramento (`betha.contabil.msc.encerramento2025`, linha 65). O código IBGE vem de `Dados.suite.licenciamento.v1.entidades` com `contextoExecucao.idEntidade` (linha 46).
- Os scripts de saldos de conta corrente (`conta-correntes-saldos-*-siconfi*`) **não** geram arquivo: eles gravam (veja abaixo e `# CLASSIFICADOR`).

### Padrão: SIOPE e SIOPS

- **SIOPS** (2020–2026, 7 scripts): é só orquestração. `siops.params.execucao_<ano>.resolver(parametros)` resolve os parâmetros. Cada componente de apuração tem `gerar(params)` e é importado só se `paramsExecucao.gerarX()`. O log vai por um componente próprio (`siops.log_<ano>`: `info`, `aviso`, `erro`). Antes de tudo roda `validator.validateAllLayouts()`.

```groovy
def executar = { componente ->
  log.info("Gerando ${componente.METADADOS.nome}")
  componente.gerar(params)
  log.info("Geração ${componente.METADADOS.nome} finalizada")
}
if (paramsExecucao.gerarReceitas()) {
  def receitas = importar "siops.apuracao.receitas_2026"
  executar(receitas)
}
```
Visto em: `siops-2026-gerar-arquivo` (linhas 33–42). O arquivo não aparece no script: o provável é que os componentes chamem `Resultado.arquivo`.

- **SIOPE** (2019–2026 e 2026-RJ, 9 scripts, ~1.300 a 2.300 linhas): o script faz a apuração. Parâmetros `p_exercicio` e `p_bimestre`. CSV com `[encoding: 'iso-8859-1', delimitador: ";", entreAspas: "N"]` (`prestacao-de-contas-siope-2026`, linhas 172–174). Flags (`GERAR_LOG`, `LOG_FUNCIONARIOS`, `LOG_REGISTROS`) decidem quais arquivos extras sair (linhas 2005–2028). O Anexo 8 é delegado a `AN8.relatorioExecutar(param, arquivoCSV)` (linha 2003).
- Os 4 SIOPE marcados `grava` são falso alarme (`.put` em mapa). `funcionarioContabil.lista(campos: ...)` (linha 2014) é leitura.

### Padrão: DIRF

`geracao-de-arquivo-dirf-2019` a `-2025` (7 scripts, só leitura). O script lê os parâmetros num mapa `params` que inclui o próprio arquivo (`arq`). Componentes por ano preenchem esse mapa e escrevem no arquivo:

```groovy
dadosDirf = importar "betha.contabil.dirf.consultadados_2025"
  dadosDirf.geracaoDadosDIRF(params)
if(params.mapaPessoaFisica.size() > 0 || params.mapaPessoaJuridica.size() > 0){
  dadosDirfCab = importar "betha.contabil.dirf.cabecalho_2025"
    dadosDirfCab.identificadorDirf(params)
    dadosDirfCab.identificadorRESPO(params)
    dadosDirfCab.identificadorDECPJ(params)
  dadosDirfCtd = importar "betha.contabil.dirf.identificadorconteudo_2025"
    dadosDirfCtd.identificadorBPFDEC(params)
    dadosDirfCtd.identificadorBPJDEC(params)
    dadosDirfCab.identificadorFIMDirf(params)
}
Resultado.arquivo(arquivoDirf)
```
Visto em: `geracao-de-arquivo-dirf-2025` (linhas 94–114). O arquivo é `Arquivo.novo("DIRF_Contabil_${exercicio}.txt", 'txt', [encoding: 'iso-8859-1'])` (linha 51). Parâmetros opcionais com `?.selecionado?.valor?:"0000"` e validação cruzada com `suspender` (linhas 15–25).

`efd-reinf-dirf-2024/2025` monta a DIRF a partir da configuração do EFD-REINF:
- Fixa `exercicio = 2025` e a chave anual da DIRF no código (linhas 1–2).
- Simula parâmetros com `parametros.put('exercicio', [valor: exercicio])` e `parametros.put('layout', [selecionado: [valor: "..."]])` (linhas 19–21), depois chama `configuracao.integracao(parametros)` (linha 24).
- Busca credores em páginas de 100 com `listaIds.collate(100)` (linhas 301–305, 322).
- Põe um arquivo por entidade no mesmo zip: `Resultado.arquivo(dirf).nome("dirf_${exercicio}.zip")` (linhas 979–984).
- Pela leitura, provável só leitura. `integracao()` está no componente.

### Padrão: EFD-REINF/eSocial por componente (`ctb.efd.reinf.*`)

São 5 scripts curtos ou médios em que o envio fica **dentro do componente**:

```groovy
def configuracao = importar "ctb.efd.reinf.configuracao"
configuracao.integracao(parametros)
if(parametros.dadosEntidadeEFD.dataReferencia > dtCompetencia){
  parametros.put('dadosEntidadeEFD',parametros.dadosEntidadeEFD.dadosEntidadeEFDAlternativa)
}
(dadosEnvioCP, dadosExclusao) = parametros.integracao.executar(parametros)
cfgCarga.envio(dadosEnvioCP,dadosExclusao,layout,parametros.dadosEntidadeEFD.chave)
```
Visto em: `carga-incremental-interacao-contabil-cloud-x-esocial-escrituracao-fiscal-efd-reinf` (linhas 12–22).

- `configuracao.integracao(parametros)` injeta em `parametros` os objetos `integracao` e `dadosEntidadeEFD` (com `chave`, `cnpjEntidade`, `responsavel`). Por isso a ficha lista `put` e `integracao` como "parâmetros": é um efeito do extrator, não são parâmetros do Studio.
- `parametros.integracao.executar(parametros, false)` em `conferencia-envio-e-social` (linha 88) tem o comentário "simulando uma nova geração"; o provável é que `false` = não enviar.
- `efd-envio-para` (Custom, 1.994 linhas): envio do R-4020 em lotes `enviar.collate(TAMANHO_LOTE)` pelo `cfgCarga.envio(payloads, [], LAYOUT, chave)` (linhas 1310–1330). Ele confere se a chave é da entidade antes (linhas 1290–1304). **Atenção:** o cabeçalho diz que ele "nasce em MODO = SIMULACAO" (linha 7), mas a linha 79 está `MODO = "PRODUCAO"`.

### Padrão: Transparência Fly (cadeia de scripts executados)

Fluxo Betha em scripts numerados, chamados por `Scripts.<identificador>.executar(params)`:
1. `1-executar-envio-dados-transparencia-fly`: lê `parametroTransparencia` (chave de acesso, e-mail), faz GET e POST multipart em `https://e-gov.betha.com.br/transparencia-importacao-rest/` (`verificarenviosanteriores`, `enviararquivos`, `finalizaenvio`, `enviarArquivosPorPeriodo`), avisa por `Scripts.ctb.transparencia.fly.envia.email.executar(...)` e no fim executa `...infra.atualizadatahoraultimo` (linhas 80–229). **Grava e envia.**
2. `2-apaga-registros-da-tabela-de-controle`: `Dados.contabilidade.v1.dadoTransparencia.exclui()` **sem parâmetros** (linhas 1–2). Pela leitura, apaga toda a tabela de controle.
3. `3-gera-arquivo-transparencia-fly` (e `-outros`): executa ~40 scripts `Scripts.ctb.transparencia.fly.dados.<x>.executar(params)`, lê o txt de cada um e junta tudo num zip (só leitura):

```groovy
arquivo = Arquivo.novo(nomeArquivoZip, 'zip')
arquivoTransparencia = Arquivo.novo(nomeArquivoTxt, 'txt', [encoding: 'iso-8859-1' ]);
escreverConteudo = {
  arquivo -> percorrer(enquanto: {arquivo.contemProximaLinha()}) {
  	arquivoTransparencia.escrever(arquivo.lerLinha().substituir("—","-"));
    arquivoTransparencia.novaLinha();
  }
};
escreverConteudo(Arquivo.ler(Scripts.ctb.transparencia.fly.dados.parametros.executar(params).valor,'txt', [encoding: 'iso-8859-1']));
```
Visto em: `3-gera-arquivo-transparencia-fly` (linhas 10–26). O fim é `arquivo.adicionar(arquivoTransparencia); Resultado.arquivo(arquivo); retornar arquivo` (linhas 232–234). O script chamado devolve o arquivo com `retornar`, e quem chama lê com `.valor`.

4. `4-atualiza-data-e-hora-ultimo-envio`: `fonteParametroTransparencia.atualiza(parametros: [id: idParametro], conteudo: dhUltimoEnvio)` (linha 14). **Grava.**
5. `3-gera-arquivo-transparencia-fly-ordem-cronologica`: POST `enviarviews` e `finalizaenvioview`, depois `parametroTransparencia.atualiza` (linhas 36–65). **Grava e envia.**

**Os 64 `dados-*`** são as peças da cadeia. Cada um recebe `dataPrimeiroEnvio`, `dataHoraControleEnvio` e `idEntidade` por `parametros` (sem `.valor`, porque são passados por `executar`) e devolve um txt. Os que são incrementais perguntam a `dados-transparencia` o que mudou:

```groovy
retorno = Scripts.ctb.transparencia.fly.dados.transparencia.executar(params).valor;
dadosTransparenciaInserir = retorno.inserir;
dadosTransparenciaExcluir = retorno.excluir;
existeDados = retorno.existeDados;
```
Visto em: `dados-de-empenhos` (linhas 34–38). `dados-transparencia` lê `dadoTransparencia` dos últimos 6 exercícios (`dataHoraAlteracao`, `operacao`, `mapChaveExclusao`) e agrupa os ids em lotes de 100 já prontos como critério (`campoId in (...)`). Ele devolve um mapa com `retornar retorno` (linhas 12, 38–121). Os 30 `dados-*` marcados `grava` só caem na regra "executa outro script". O script chamado é só leitura (provável: o identificador `ctb.transparencia.fly.dados.transparencia` deve ser `dados-transparencia`, mas não está confirmado).

### Padrão: Transparência Cloud e Contas Públicas

- `interacao-contabil-cloud-x-transparencia-cloud-carga-incremental-inicial` (só leitura): importa 23 componentes `ctb.transparencia.*`. Escolhe o layout com `switch(parametros.layout.selecionado)` e lê os ids de um arquivo-parâmetro JSON (`Arquivo.ler(parametros.identificadores.valor, 'txt')`, linhas 34–35). Grava os resultados em JSON fatiados de 50 em 50, dando nome a cada arquivo dentro do zip e ao zip:

```groovy
for(i in resultado.collate(QUANTIDADE_REGISTROS_JSON)){
  JSON_LAYOUT = limparTexto(JSON.escrever(i))
  def txt = Arquivo.novo("layout_"+String.valueOf(cont)+".json", "txt")
  txt.escrever(JSON_LAYOUT)
  Resultado.arquivo(txt, "$contextoExecucao.idDatabase-$contextoExecucao.idEntidade-"...)
  cont++
}
```
Visto em: linhas 209–215 (a linha 214 está encurtada aqui). `Resultado.nome(...zip)` na linha 224.
- `...-carga-atualiza-data...`: POST e DELETE em `https://api.iteracao.transparencia.betha.cloud/...` e e-mail. **Grava e envia.**
- `envio-de-relatorios-ao-contas-publicas-transparencia-cloud` e `-fly`: leem `relatorioTransparencia(Cloud)` (url do documento, metadado), montam a "iteração" e fazem POST no portal (Cloud, linha 246) ou usam SOAP e `atualiza` (Fly). **Enviam.**

### Padrão: VDC (verificações de consistência)

São 51 scripts (`vdc-g*`, `vdc-rj*`, `vdc-sc*`, `vdc-g1-<ano>`, 2 `utilitario-conferencia-*`). Todos só leem. Os 18 marcados `grava` são falso alarme por `.put(`. O esqueleto é fixo: componentes `vdc.*`, `script.resolver(parametros)`, lista de inconsistências e `script.anexar(...)` (provável: monta a saída padrão da VDC).

```groovy
try{
  fonteDados = importar "vdc.fonte.dados"
  script = importar "vdc.script"
  numeros = importar "vdc.numeros"
  criterios = importar "vdc.criterios"
  def params = script.resolver(parametros)
  def inconsistencias = []
  ...
  script.anexar([titulo: "Saldos de contas contábeis invertidos",
                 validacao: "Foram encontradas contas contábeis com saldos invertidos dentro do período de validação.",
                 nomeCampoDescricao: "Conta",
                 nomeCampoValor: "Saldo",
                 inconsistencias: inconsistencias])
}catch(msgError){ ... }
```
Visto em: `vdc-g2-saldos-de-contas-contabeis-invertidos` (linhas 1–9, 50–55).

- Busca via componente com path params: `fonteDados.balanceteDinamico().busca(criterio:, campos:, ordenacao:, parametros: fonteDados.pathParamsBalanceteDinamico_GET(params))` (linhas 18–23). Outras: `registroContabil()` com `pathParamsRegistroContabil_GET` (9 scripts).
- Critérios prontos: `criterios.orLike('conta.mascara', ['1*','3*'])`, `criterios.andNotLike(...)` (linhas 25–27), `criterios.between` (10 scripts), `criterios.paginarIn(...)` para listas grandes no `in` (9 scripts, ex.: `vdc-g1-2022-...`, linha 12).
- `numeros.formata(valor)` em 34 scripts.
- Descarte opcional: `tentar{ importar "vdc.descarte" }` e `componenteDescarte.deleteInMap(contasContabeis)`. Pelo uso, só filtra um mapa em memória (`vdc-g3-saldos-de-contas-correntes-invertidos`, linhas 8–10 e 124–125).
- Lotes de contas: `newMapPreValidacao.keySet().idConta.collate(20)` para `balanceteDinamicoContaCorrenteResumido` (`vdc-g4-...`, linhas 253–258).

### Padrão: e-Sfinge TCE-SC (SOAP)

São 9 scripts. `contabilidade-enviar-dados-e-sfinge` (1.027 linhas) recebe `user`, `pw`, `exercicio`, `bimestre`, `entidade` e `assunto` (linhas 15–20). Para cada assunto ele faz assim:
1. Executa um gerador (`Scripts.gerar.textojuridico.executar(...)`).
2. Lê o arquivo que o gerador deixou numa variável: `Arquivo.ler(a.variavel('arquivoTxt'),'txt')`.
3. Executa `Scripts.esfinge.enviar.executar(parametrosEnvio)`.
4. Devolve o log e os dados com `Resultado.arquivo(arq, "textojuridico_dados.txt")` (linhas 62–81). **Envia ao TCE.**

Os SOAP curtos (`obtertoken`, `obtersituacaotoken`, `iniciartransferencia`, `finalizartransferencia`, `cancelartransferencia`, `enviarassunto-v3-0`, `e-sfinge-token`) seguem este modelo:

```groovy
se(!UTILIZAR_BASE_TESTES) {
	url = "https://esfingews.tce.sc.gov.br/esfinge/services/" + wsdl;
} senao {
	url = "https://esfingews.dev.tce.sc.gov.br/esfinge/services/" + wsdl;
}
servico = Soap.servico(url, namespace, prefixo);
servico.cabecalho('Accept-Encoding','gzip|deflate')
```
Visto em: `obtertoken` (linhas 31–38). Usuário e senha vêm de parâmetros (`parametros.user.valor`, `parametros.pw.valor`, linhas 24–25), não estão no código. `e-sfinge-token` imprime o token no log (linhas 153 e 184).

### Padrão: Portal do Gestor (8 scripts, um por ano)

O script só monta `param` com a chave de integração e a URL do serviço e chama ~25 componentes `betha.contabil.pg.*.indicador*(param)`, cada um em `tentar{...}tratar{ imprimir "[ERRO] - ..." }`.

```groovy
if(Variavel.BTH_CONTABIL_CHAVE == null){
  suspender("\n[ERRO] - A variável de ambiente não está configurada para essa entidade. Entre em contato com seu Canal de Atendimento.")
}
...
param  = [
  token : Variavel.BTH_CONTABIL_CHAVE,
  ...
  url : "https://portaldogestor.betha.cloud/service-layer-portal-gestor/api",
```
Visto em: `integracao-portal-do-gestor-2026` (linhas 21–23, 36–50). O comentário diz que os componentes "alimentarão os dados" do portal. Pela URL e pela chave, o provável é que **enviem** os indicadores. Não executar.

### Padrão: gravação em lote pelo service layer

É o modelo de 30+ scripts que gravam (`inserir-marcadores`, `csv-importar-plano-de-contas`, `staf-r-desativar-retencoes-aplicacoes-no-exercicio`, `bloqueio-periodos-externo`, `zerar-conta-contabil-transferir-saldo-entre-contas` etc.):
- Autenticação por `Http.servico(url).chaveIntegracao(Variavel.BTH_CONTABIL_CHAVE)`. 16 scripts começam com `if(Variavel.BTH_CONTABIL_CHAVE == null){ suspender(...) }`. Outros recebem `Authorization` e `User-Access` por parâmetro ou leem o token da entidade (`Scripts.unidadegestora.importar().retornaEntidade(entidade).token`, `staf-r-...`, linhas 6–8).
- Corpo: lista de `[idIntegracao: "<n>", content: [...]]`, enviada em blocos (50 em `inserir-marcadores`, `collate(25)` em `staf-r-...`).

```groovy
percorrer(marcadoresProducao){
  cont++
   json = [
	  idIntegracao: String.valueOf(cont),
    	content : [
			descricao: item
        ]
  ];
 jsonEnvio << json
 if(cont == 50){
   servico = Http.servico('https://con-sl-rest.betha.cloud/contabil/service-layer/v2/api/marcadores')
   conteudo = servico.chaveIntegracao(Variavel.BTH_CONTABIL_CHAVE)
                     .POST(jsonEnvio, Http.JSON);
```
Visto em: `inserir-marcadores` (linhas 131–147). O POST está numa linha separada do `Http.servico`, e esse detalhe engana o classificador (veja `# CLASSIFICADOR`).

- Acompanhamento do lote: GET em `.../service-layer/v2/api/lotes/<idLote>` até o status sair de `NAO_PROCESSADO`, com `esperar 3.segundo` (`staf-r-...`, linhas 109–130). `bloqueio-periodos-externo` usa `esperar(1.segundo)` e `esperar(10.segundo)` (linhas 75, 83). A referência (`referencia/bfc-scripts/api-script.md`, linhas 193–195) recomenda agendar em vez de `esperar`.
- Paginação de GET no service layer: `limit`/`offset` e `hasNext`:

```groovy
while(hasNext){
  urlConsulta = "https://con-sl-rest.betha.cloud/contabil/service-layer/v2/api/fases/?limit=$limit&offset=$offset"
  offset = offset + limit;
  httpConsulta = Http.servico(urlConsulta).chaveIntegracao(Variavel.BTH_CONTABIL_CHAVE).GET();
  httpConsulta = httpConsulta.json();
  hasNext = httpConsulta.hasNext
  for(get in httpConsulta.content) {
    consultaGET << get ;
  }
}
```
Visto em: `escritura-saldos-iniciais-siconfi` (linhas 55–64).

### Padrão: API de tela (con-api-rest) com token de usuário

`atualiza-propostas-receitas-despesas`, `atualiza-programacao-receitas-despesas`, `custom-importar-projecoes-atuariais-contabil-api-de-tela`, `replicacao-do-desmembramento-da-receita` e `sigein-*`: `Http.servico('https://con-api-rest.betha.cloud/contabilidade/api/loas/{loa_id}/...')` com `.cabecalho('authorization', 'bearer '.concat(p_token_tela)).cabecalho('user-access', p_user_access)`. Token, user-access e app-context vêm de parâmetros (`atualiza-propostas-...`, linhas 9–11 e 19–22). Os placeholders `{loa_id}`/`{id}` são preenchidos no PUT: `SVC_PROG_REC.PUT(in_payload, Http.JSON, [loa_id: getIdLoa(), id: in_idProg])` (linha 166). Log em `Arquivo.novo('log.csv', 'txt')` (linha 14).

### Padrão: consultas e utilidades (só leitura)

Os 13 restantes são scripts curtos que imprimem ou devolvem um mapa: `contexto` (imprime `contextoExecucao.anoExercicio`), `lista-das-entidades-do-contabil-no-municipio` (`entidadesDetalhamento.busca` + `imprimir`), `buscar-dados-de-despesas-do-desktop-x-cloud-fonte-csv` (devolve o mapa De-Para com `retornar mapaDeXPara`, linha 25) e `custom-*`/`pedro-c-*` de diagnóstico. `exportacao-de-diarias-para-folha-rj` (Custom) gera CSV de importação e um resumo com `Resultado.arquivo` (linhas 143, 172, 199–200). `exportar-saldos-para-prefeitura` (Custom) gera vários txt com `criarArquivoZerado` e `Resultado.nome("Consolidacao_" + ...)` (linhas 113, 238). `manad` gera um txt ISO-8859-1 com um componente por bloco (`betha.contabil.manad.bloco050` … `bloco9`, linhas 74–100). `cidades-gerar-arquivos-*` (Custom) usa `util_cidades_estruturas.getXml*`. O nome "CidadES" sugere TCE-ES (provável).

### Notificações e log

- **`bth.contabil.utilitarios.notifica.execucao`**: 53 scripts, sempre no `catch`, seguido de `suspender`:

```groovy
}catch(msgError){
  def notificacoesUtil = importar 'bth.contabil.utilitarios.notifica.execucao'
  notificacoesUtil.setMsgError(tipo: "SIOPS", isMsgApp: true, exercicio: parametros.exercicio.valor);
  suspender("${msgError.toString()}");
}
```
Visto em: `siops-2026-gerar-arquivo` (linhas 75–81); também em MSC, RREO, RGF, DCA, SIOPE, VDC, REINF e Transparência Cloud. Pelo nome e por `isMsgApp: true`, o provável é que mande notificação no app. Como só roda em caso de erro, o efeito é pequeno, mas existe.
- `Notificacao.nova(...).para(usuario.id).enviar()`: 4 scripts, ex.: `inserir-nfs-e-originadas-do-monitor-df-e-selecao-de-entidades` (linhas 95–97).
- `Email.novo()`: 6 scripts (`envia-email`, `custom-envio-de-alerta-de-limite-da-rcl`, NF-e/NFS-e, Transparência Cloud, `efd-envio-para`).
- `imprimir` aparece em 281 scripts. Muitos imprimem token ou chave (veja "Erros nos exemplos").
- `suspender` em 142 scripts. 82 usam `try/catch` e 34 usam `tentar/tratar` (este último quase sempre só para `importar` opcional).

### Arquivos e resultado (resumo)

| Uso | Scripts |
|---|---|
| `Arquivo.novo` | 329 (tipo `txt` 391 vezes, `csv` 86, `xml` 37, `zip` 5) |
| `Resultado.arquivo(arq)` | 327 |
| `Resultado.arquivo(arq, "nome no zip")` | 4 (`contabilidade-enviar-dados-e-sfinge`, Transparência Cloud) |
| `Resultado.arquivo(arq).nome("x.zip")` | 2 (`efd-reinf-dirf-*`) |
| `Resultado.nome("x.zip")` | 19 (SIGFIS, Transparência Cloud, consolidação) |
| zip manual: `Arquivo.novo(n,'zip')` + `.adicionar(txt)` | 5 (Transparência Fly, `5-gera-dados-movimentacao-despesa-natureza`) |
| `Arquivo.ler(parametros.x.valor, ...)` (arquivo como parâmetro) | 23 |
| `retornar` do arquivo ou mapa para quem chamou por `executar` | todos os `dados-*`, `dados-transparencia`, `buscar-dados-de-despesas-...` |
| `collate(n)` | 227 (1000 nos arquivos de fase, 100 em critérios, 50 em JSON e envios) |

O CSV costuma sair com `[encoding: 'iso-8859-1', delimitador: ";"]` (SIOPE) ou `[delimitador:';']` (MSC). O txt de tribunal sai com `[encoding: 'iso-8859-1']` (DIRF, MANAD, Transparência Fly).

### Erros nos exemplos (não copie)

- `staf-r-desativar-retencoes-aplicacoes-no-exercicio`, linha 67: `token = 'Bearer ' + token` dentro do `percorrer(...collate(25))`. Do segundo lote em diante o cabeçalho vira `Bearer Bearer ...`. A linha 18 põe o token na URL (`tokeninfo?access_token=`) e a linha 22 o imprime.
- `atualiza-propostas-receitas-despesas` e `atualiza-programacao-receitas-despesas`, linha 13: `p_dry_run = (...valor == 'NAO')`, e o PUT roda em `se(!p_dry_run)` (linhas 387/393 e 667/685). Escolher "NAO" no dry-run **não** grava, e qualquer outro valor grava. Provável inversão; confira as opções da lista no Studio.
- `efd-envio-para`, linha 79: `MODO = "PRODUCAO"`, contra o cabeçalho, que promete simulação.
- `inserir-marcadores`, linhas 142–159: quando o total é múltiplo de 50, o POST final manda lista vazia.
- `1-inscricao-de-restos-a-pagar-do-exercicio-2024-parte-1-rj`, linha 391: `JSON.escrever(ARRAY_JSON)` sem usar o retorno (inofensivo).
- `apresentacao-google-forms`, linhas 10–27: `while(proximo)` sem limite, chamando API externa a cada página.
- Token ou chave no log: `inicio-do-exercicio-2019` (linhas 35 e 145), `conta-correntes-saldos-iniciais-siconfi*` (`imprimir "Chave :" + chave`, ex.: `-2024-sc` linhas 737 e 770), `automatizacao-de-encerramento-de-periodos-externo-demais-entidades` (linha 40), `sigein-implantacao-descartar-origens-via-api-de-tela` (linha 8), `e-sfinge-token` (linhas 153 e 184).
- **Segredos literais:** tokens comentados em `atualiza-propostas-receitas-despesas` e nos 7 `conta-correntes-saldos-*-siconfi-*-sc`, e a chave e o token de um webhook do Google Chat em `1-inscricao-de-saldos-iniciais-remanescentes-do-exercicio-anterior-2023-parte-1-sc`. Foram trocados por `<REDIGIDO>` na extração. Nunca deixe token, chave ou webhook no código: use parâmetro ou `Variavel.*`.

### Scripts que gravam (não executar no cliente)

| Tipo de operação | Como aparece | Exemplos |
|---|---|---|
| Lote no service layer do Contábil (POST/PUT/PATCH/DELETE) | `Http.servico('https://con-sl-rest.betha.cloud/contabil/service-layer/v2/api/<recurso>').chaveIntegracao(...)`, ou `contabil-sl.cloud.betha.com.br` (antigo) | `inserir-marcadores` (marcadores), `csv-importar-plano-de-contas` (contas contábeis), `exclusao-de-datas-finais-das-contas-contabeis-do-plano-de-contas` e `replica-campo-adicional-conta-stn` (PUT contas), `put-generico-de-credores-falta-ajustes` (PUT credores), `staf-r-desativar-retencoes-aplicacoes-no-exercicio` (DELETE retenções-exercício), `implantacao-descarte-automatico-de-origens-da-despesa-extra`, `excluir-comprovantes-com-valor-diferente-das-nfs-e-originadas-do-monitor-df` (DELETE e POST comprovantes), `inserir-nf-e-*`/`inserir-nfs-e-*` (POST comprovantes), `pedro-c-finalizador-de-prestacao-contabil` (prestações de contas), `envio-de-diaria-frotas-x-contabil` e `em-criacao-integracao-contabil` (diárias), `contabil-td-programacao-financeira-*` (PUT cronograma), `realizar-transferencias-entre-entidades-rj` |
| Bloqueio e encerramento de períodos | POST/PUT `bloqueios-operacionais` | `bloqueio-periodos-externo`, `automatizacao-de-encerramento-de-periodos-externo-demais-entidades` |
| Escrituração e lançamentos | POST `lancamentos-contabeis`, `contas-correntes-lancamentos`, `inicia-escrituracao`, `saldos-iniciais-itens` | `zerar-conta-contabil-transferir-saldo-entre-contas`, `xml-importacao-balancont`, `xml-importacao-balancorr`, `escritura-saldos-iniciais-siconfi`, `reescrituracao-de-saldos-iniciais-via-api` (PUT na API de escrituração) |
| Saldos de conta corrente (SICONFI) por componente | `utilitariosInicioExercicio.enviaLoteServiceLayer(APIServiceLayer, registro, token, ...)` | os 14 `conta-correntes-saldos-*-siconfi*`; DELETE em `excluir-conta-correntes-saldos-abertura-siconfi` e `-iniciais-siconfi` |
| Plano de contas e configurações por componente | `importar("bth.util.update.plano.contas").updateAccounts(...)`, `updateNR`, `updateND`; `importar("dpr.orquestracao.config")` `.aplicar`/`.criar` + `params.geracao.insercao` | `plano-de-contas-e-ementarios`, `orquestracao-aplicar-configuracoes-flexibilizadas`, `orquestracao-enviar-configuracoes`, `sigein-orquestrar-plano-de-contas`, `replicar-plano-de-contas-2020-sc` |
| API de tela (token do usuário) | `con-api-rest.betha.cloud/contabilidade/api/...` com `bearer` + `user-access` de parâmetro | `atualiza-propostas-receitas-despesas`, `atualiza-programacao-receitas-despesas`, `custom-importar-projecoes-atuariais-contabil-api-de-tela`, `insercao-marcadores-delib248-ecp`, `replicacao-do-desmembramento-da-receita`, `sigein-preencher-desmembramento-da-receita`, `sigein-implantacao-descartar-origens-via-api-de-tela` |
| Escrituração de conta corrente (API `esc-api-rest`) | DELETE/POST `configuracoes-planos-contas/.../mascaras-contas-contabeis` | `delete-post-importacao-conta-corrente-2022` |
| Fonte adicional (CSV) | POST multipart em `https://ctb-fontes-dados.betha.cloud/contabilidade/fontes-adicionais/configuracoes/<fonte>/dados` ou `.../service-layer/v2/api/fontes-adicionais` | `importacao-fonte-de-dados-csv-exercicios-anteriores-contabil` (3 versões), `importacao-fonte-adicional-tema-fontedadosdespesasrestosdesktopcsv-sigein` |
| Vínculos de funcionários por componente | `importar "bth.contabil.auxiliar.envio.dados"` + `setEnvioLote(verbo: "POST"/"DELETE", url: "funcionarios-empenhos"...)` | `remanejamento-dos-vinculos-dos-funcionarios-nos-empenhos` |
| Grupos de permissões | POST `.../user-accounts/v0.1/api/management/groups` | `custom-carga-inicial-grupos-e-permissoes-contabil`, `-script`, `custom-orquestrar-grupos-e-permissoes` |
| Outro sistema | POST `services.almoxarifado.betha.cloud/.../conversoes/lotes/fornecedores`; Planejamento `pla-sl-rest` | `migracao-envio-fornecedores-csv`, `enviar-escrituracao-da-loa` |
| Tema de dados (`atualiza`/`exclui`) | `parametroTransparencia.atualiza(...)`, `dadoTransparencia.exclui()` | `4-atualiza-data-e-hora-ultimo-envio`, `3-gera-arquivo-transparencia-fly-ordem-cronologica`, `envio-de-relatorios-ao-contas-publicas-transparencia-fly`, `2-apaga-registros-da-tabela-de-controle` |
| Envio a portal ou tribunal | POST multipart Transparência Fly/Cloud; `Soap.servico` e-Sfinge; componentes REINF (`cfgCarga.envio`, `parametros.integracao.executar`); Portal do Gestor | `1-executar-envio-dados-transparencia-fly`, `interacao-...-carga-atualiza-data...`, `envio-de-relatorios-ao-contas-publicas-*`, `contabilidade-enviar-dados-e-sfinge` + 7 SOAP, `carga-incremental-...`, `r-1070-...`, `efd-envio-para`, `interacao-contabil-cloud-x-esocial-...`, `integracao-portal-do-gestor-*` |
| Mensagens | `Email.novo`, `Notificacao.nova`, webhook Google Chat, GET com parâmetros em Apps Script | `envia-email`, `custom-envio-de-alerta-de-limite-da-rcl`, `1-inscricao-de-saldos-iniciais-...-2023-parte-1-sc` (linha 636), `apresentacao-google-forms` (linha 18) |
| Notificação no erro | `notifica.execucao.setMsgError(...)` no `catch` | 53 scripts (veja "Notificações e log") |

Os que só leem, conferidos por amostra: 176 arquivos de fase de encerramento, os 34 geradores SICONFI, 19 SIGFIS, 16 SIOPE/SIOPS, 7 DIRF, 51 VDC, os `dados-*` da Transparência, `3-gera-arquivo-transparencia-fly*` (exceto `-ordem-cronologica`), MANAD, CidadES, consolidação e exportação de diárias. Mesmo esses podem notificar no `catch`.
