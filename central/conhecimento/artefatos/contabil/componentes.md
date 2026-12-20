# Componentes do Contábil

Componente é um script do tipo `COMPONENTE` que outros scripts importam (`importar("nome")`, `importar "nome"` ou `Scripts.nome.importar()`). O nome usado no `importar` é o `identificador` do componente, ou o seu identificador público.

Levantamento de 2026-11-30, feito pela API do Studio na entidade Custom:
- **Ponto de partida:** os 838 nomes diferentes importados pelos exemplos de `exemplos/contabil/`. Nas famílias que têm uma versão por ano, ficou só a mais recente; os imports internos dos componentes foram seguidos.
- **385 componentes resolvidos:**
  - 364 com código legível (350 da Betha, 14 da Custom), somando 25 MB;
  - 21 com o código protegido pela Betha (erro 422).
- **132 deles são tabelas de dados**, e não lógica: os layouts do SIOPS, o mapa da MSC do ranking STN, as listas de naturezas da receita da DCA e a posição no ranking STN.
- **17 nomes importados não existem** (ou não estão acessíveis) na Custom. Entre eles: `dev.test`, `anexo13_saldos_exercicio_anterior_2024_teste`, `util_cidades_estruturas`, `util_cidades_funcoes`, `unidadegestora`, `componente_rreo_anexo8_pr_2026`, `componente_rgf_anexo1_pr_2026`, `componente_rgf_anexo2_pr_2026`, `lrf_pr_descarte`, `con_38412_despesa`, `con_38413`, `bth.util.relaciona.contas`, `dpr.utils.copia` e quatro `siops.configuracao.*_2026` estaduais. Um exemplo que importa um deles não roda na Custom.

**Código no repositório:** os 20 componentes mais usados estão em `exemplos/contabil/componente-<nome>/` (ficha + `componente.groovy`). O estudo de cada um fica na seção "Os 20 componentes estudados", abaixo. Os outros estão listados aqui só pelo nome. Para ler um deles, use a API de scripts (`.claude/skills/extrair-base/SKILL.md`, "Caminho rápido pela API").

## Famílias

| Família (nome no `importar`) | Mantido por | Qtde (versão recente) | Para que serve |
|---|---|---|---|
| `utilitarios_contabil_cloud` | Betha | 1 (67 KB) | Funções gerais: máscaras, configurações, assinaturas, datas. É o mais importado: 431 exemplos |
| `custom_utilitarios_formatacoes_contabil`, `sigein_util_contabil`, `sigein_util_contabil_r`, `util_service_layer` | Custom | 4 | Formatação (versão Custom), utilitários Sigein e tokens do Service Layer (`util_service_layer` tinha tokens Bearer literais, redigidos na extração) |
| `bth.contabil.utilitarios.*` (`auxiliar.cadastral`, `encerramento.inicio`, `escrever.json`, `notifica.execucao`, `config.contabeis20xx`) | Betha | 8 | Cadastros auxiliares (recursos, naturezas), encerramento e início de exercício, JSON, notificação de erro e configurações contábeis do exercício (142–175 KB por ano) |
| `bth.contabil.encerramentoinicio.gerar.arquivo`, `utilitarios_encerramento_inicio_exercicio`, `etapas_inicio_exercicio`, `inicio_*`, `saldos_abertura_inscricao_restos` | Betha | 9 | Fases e etapas do encerramento e do início de exercício (inscrição de restos, saldos de abertura, resultados acumulados) |
| `componente_rreo_anexoN_2026` (1 receitas/despesas/intra, 2, 3, 4, 6, 7, 8, 9, 10, 11, 12, 13, 14) | Betha | 15 (7–391 KB) | Apuração dos anexos do RREO. Há variantes da Custom: `componente_rreo_anexo6_2026_custom` e `componente_rreo_anexo8_2026_rj` |
| `componente_rreo_anexo3_stn_20xx`, `componente_rgf_anexo1_stn_20xx` | Betha | 4 | "Fonte STN" do anexo: provável leitura dos valores vindos do SICONFI |
| `componente_rgf_anexoN_2026` (1, 1 consórcio, 2, 3, 4, 5 executivo/legislativo/consórcio), `componente_excecoes_rgf_2026` | Betha | 9 | Apuração dos anexos do RGF |
| `componente.dca.anexo.i?_20xx`, `componente_siconfi_dca_*`, `componente.siconfi.dca.id.if.equiv.natureza20xx` | Betha | ~25 | DCA (Anexos I-C a I-G) e equivalência de naturezas |
| `componente_siconfi_rreo_*_2026`, `componente_siconfi_rgf_*_2026` | Betha | 4 | Geração do XML/XBRL do SICONFI (RREO e RGF), com os "contextos" |
| `betha.contabil.msc*`, `betha.contabil.matriz.saldos.contabeis.utilitarios` | Betha | ~18 | Matriz de Saldos Contábeis: geração, encerramento, validações e relacionamento estadual (SC) |
| `componente.ranking.stn_20xx`, `componente.util.ranking.stn_20xx` (+ tabelas `componente.mapa.msc.ranking.*`, `componente.posicao.ranking.*`) | Betha | 8 (+8 tabelas) | Checklist do ranking da qualidade da informação da STN |
| `siope.*_2026`, `estrutura.*.siope_2026` | Betha (+1 Custom RJ) | ~8 | SIOPE: estrutura do aplicativo (267 KB), validações, relacionamento de naturezas, AN8 |
| `siops.*_2026` (apuração, params, validator, log, naturezas, importador) + ~100 `siops.layout_*` | Betha | ~14 (+~100 tabelas) | SIOPS (saúde). Os layouts são tabelas de linhas por fonte e subfunção |
| `util_sigfis_funcoes_2026`, `util_sigfis_arquivos_2026`, `util_sigfis_dados_2026`, `util_sigfis_tabelas_2026`, `siconfi_tabelas_2026` | Custom | 5 (21–295 KB) | SIGFIS do TCE-RJ: funções, arquivos, consultas e tabelas |
| `vdc.*` (`script`, `numeros`, `fonte.dados`, `criterios`, `descarte`, `tipos`, `siconfi.stn_2026`) | Betha | 7 | Verificações de consistência (VDC) |
| `util.log` | Betha | 1 (85 KB) | Pré-validações com log em HTML |
| `ctb.efd.reinf.*` | Betha | 16 | EFD-REINF: configuração da integração, eventos R-2010/R-4000 etc. e fechamento/reabertura |
| `ctb.transparencia.*`, `componente_rel_contas_publica*` | Betha | 6 | Transparência Cloud/Fly e Contas Públicas |
| `betha.contabil.sl.*`, `betha.contabil.pg.*` | Betha | ~7 | Service Layer (envio, lotes, logs) e indicadores do Portal do Gestor |
| `dpr.orquestracao.*`, `dpr.passo.*`, `dpr.utils.*` | Betha | ~30 (4 protegidos) | Orquestração de configurações contábeis (plano de contas, eventos, equivalências, contas correntes); **grava** |
| `bth.util.update.*`, `bth.contabil.auxiliar.envio.dados` | Betha | 4 | Atualização de plano de contas e naturezas e envio de lotes ao Service Layer; **grava** |
| `betha.contabil.dirf.*`, `betha.contabil.manad.*` | Betha | ~5 | DIRF e MANAD |
| `ctb.utilitarios.esfinge` | Betha | 1 | e-Sfinge (TCE-SC) |
| Outros: `anexo13_saldos_exercicio_anterior*`, `anexo14.anexosmensais.anoant2019`, `anexo18_exercicio_anterior`, `util_balanco_orcamentario_financeiro`, `componente.emenda.constitucional*`, `copia_demonstrativo_metas_anuais_2026`, `configuracao_lrf_estadual_20xx`, `valor_receita_corrente_liquida`, `util_filtro_nivel_conteudo`, `utilitarios_formata_texto_cloud`, `componentes_xml_mapa_balanc*` (Custom), `pdc.*` | Betha/Custom | ~18 | Saldos do exercício anterior para os anexos 13, 14 e 18, EC 109, metas da LDO, RCL, filtro por nível de organograma, XML Balancont/Balancorr |

## Os 20 componentes estudados

Os 20 componentes mais importados pelos exemplos. O código de cada um está em `exemplos/contabil/componente-<nome>/componente.groovy`, com o nome do `importar` trocando `.` e `_` por `-`. Cada código foi conferido por tamanho e hash contra o Studio (revisão de 2026-11-30). As linhas citadas são as desse arquivo.

Formas de importar vistas nos exemplos (todas funcionam): `x = importar("nome")`, `x = importar 'nome'` (sem parênteses) e `x = Scripts.nome.importar()`. Para contar o uso de um componente, procure as três formas.

| Componente | Linhas | Grava ou envia? |
|---|---|---|
| utilitarios_contabil_cloud | 1444 | não (só um GET de tokeninfo) |
| custom_utilitarios_formatacoes_contabil | 163 | não |
| util_filtro_nivel_conteudo | 130 | não |
| util_service_layer | 31 | não sozinho, mas entrega o Bearer para quem grava |
| sigein_util_contabil | 463 | não |
| bth.contabil.auxiliar.envio.dados | 73 | **sim** (POST/PUT/DELETE no Service Layer) |
| bth.contabil.utilitarios.auxiliar.cadastral | 1175 | não |
| bth.contabil.utilitarios.encerramento.inicio | 178 | não |
| bth.contabil.encerramentoinicio.gerar.arquivo | 169 | não (gera CSV) |
| bth.contabil.utilitarios.escrever.json | 84 | não |
| bth.contabil.utilitarios.notifica.execucao | 58 | **sim** (POST em webhook do Google Chat) |
| util.log | 1671 | chama um serviço externo de UUID |
| vdc.script, vdc.numeros, vdc.fonte.dados, vdc.criterios | 86, 7, 94, 73 | não |
| util_sigfis_funcoes_2026 | 461 | não |
| util_sigfis_arquivos_2026 | 3982 | não (gera XML) |
| componente_rreo_anexo3_2026 | 1359 | não |
| componente_rgf_anexo1_2026 | 2146 | não |

### utilitarios_contabil_cloud

Componente "canivete" padrão Betha do Contábil. Junta formatação de máscaras (natureza, recurso, organograma), montagem de critérios por intervalo de números de documento, assinaturas de relatório e a linha de rodapé SIAFIC. Quase todo relatório oficial do Contábil importa ele.

**Funções exportadas** (export em L1405)

| Função | Parâmetros | Devolve | Linha |
|---|---|---|---|
| getToken | texto (token) | mapa do JSON de tokeninfo | 1 |
| validaChaveAcesso | texto (chave) | nada; `suspender` se vazia/expirada/inválida | 9 |
| completarComZeros | número qtd | texto com qtd zeros | 22 |
| configuracoesCloud | exercício (número ou texto; vai em `in (...)`) | **lista** de mapas `[configuracao: "NATUREZA_DESPESA"…, id: ...]` (5 itens) | 31 |
| configuracoesCloudV2 | exercício | mapa `[naturezaDespesa, naturezaReceita, recurso, organograma, funcional]` com ids | 67 |
| formatacoesUtilitarias | tipo texto (CNPJ, CPF, CEP, TELEFONE), campo texto | texto formatado | 89 |
| formatacaoMascara | mapa `[configuracao, id]` (um item de configuracoesCloud) | lista de `[digitos, separador]` por nível | 126 |
| formatarCampo | lista de níveis (de formatacaoMascara), texto sem máscara | texto com separadores | 195 |
| getPlanoContas | idEntidade, exercicio (posicionais) | id da configuração do plano de contas, ou "" | 213 |
| numeracaoDocumentoNumeroControle | lista de textos ("10", "20-30") | texto de critério sobre `documento.documentoEscrituracaoNumeroControle` | 223 |
| numeracaoDocumentosLotes | idem | critério sobre `numeroCadastro.numero` | 296 |
| numeracaoDocumentosLotesSubEmpenho | idem | critério sobre `numero` | 376 |
| numeracaoDocumentosLotesOrdem | idem | critério sobre `pagamento.numeroCadastro.numero` | 456 |
| numeracaoDocumentosLotesLiquidacao | idem | critério sobre `liquidacao.numeroCadastro.numero` | 536 |
| numeracaoDocumentosLotesEmp | idem | critério sobre `empenho.numero` | 614 |
| pontuar | número | texto "1.234,56" | 688 |
| geraAssinatura | mapa `[codigoAssinatura, entidade]`, debug | lista `[nome, cpf, funcao, complemento]` | 705 |
| geraAssinaturaPorConfiguracao | id da configuração de assinatura, debug | lista `[nome, cpf, funcao, complemento, ordem]` | 749 |
| converteData | texto "yyyy-MM-dd" | data | 797 |
| estagioRetencao | mapa `[exercicio]` | texto `estagioEfetivacaoRetencao` ou "" | 804 |
| estagioRetencaoEntidade | mapa `[exercicio]` | idem, por entidade | 813 |
| getNivelPlanoContas | mapa `[configPlanoContasId, entidade, exercicio]` | nº de níveis da máscara, ou `false` | 823 |
| nivelContasUf | — | mapa UF → `[nivel: n]` fixo | 853 |
| getExercicioImplantacao | — | `[mapImplantacao: idEntidade→[anoImpantacao], anosImplantacao: "2019,2020"]` | 875 |
| siaficIdentificacao | — | texto "Sistema Contábil - Betha Sistemas. Usuário: … Emissão: … Protocolo: " | 905 |
| getTipoConta | texto (SALARIO, CORRENTE, POUPANCA) | "Salário", "Corrente", "Aplicação" | 913 |
| ultimoDiaMes | mes, ano (texto ou número) | data do último dia | 923 |
| configRecursosSTN | exercício | mapa numeroRecurso → `[fonteDestinacao, codExecucao]` | 929 |
| retornaIdPorMascaraConta | lista de máscaras, planoContasId, delimitador='%', tipo='ANALITICO' | lista de ids de conta contábil | 964 |
| contasBuscaContasPai | planoContasId | mapa idConta → `[id, mascara, descricao, tipo, nivel, contasPai: [...]]` | 972 |
| rangeDate | data inicial, data final, qtdDias=10 | lista de pares `["yyyy-MM-dd","yyyy-MM-dd"]` | 1040 |
| getAssinatura | id assinatura (ou nulo), ehAmbienteSistema (bool), **mapa** ordemAcertividade (é alterado), lista regex (ex. `['NOTA','TODAS']`), debug | lista de assinantes | 1083 |
| defineAssinatura | linha (mapa com `numeroOrgao`, `numeroUnidade`, `dataRegistro`), mapa ordemAcertividade, debug | nada; grava `listaAssinaturas` dentro da linha | 1228 |
| getChaveAcessoIntegracao | tipo (texto, opcional) | **accessToken** de integração da entidade | 1336 |
| getNivelOrganogramas | exercício | maior nível do organograma, ou 0 | 1353 |
| formatarParaMoedaBrasil | número/texto | texto "1.234,56" | 1360 |
| encontraPrefeitura / encontraCamara | — | id da entidade (por nome), ou 0 | 1379 / 1392 |

`getExcessoesChaveAssintura` (L1075) é interna (não exportada).

**Fontes `Dados.*`**
- `contabilidade.v1.parametrosOrcamentarios` — critério `exercicio.ano in (X)` / `= X`; campos `configNaturezaDespesa/Receita/Organograma/Recurso/Funcional(id)` (L32, L68, L806, L950); também `estagioEfetivacaoRetencao`.
- `parametrosOrcamentariosEntidades` — `estagioEfetivacaoRetencao` (L815).
- `nivelNaturezaDespesa`, `nivelNaturezaReceita`, `niveisRecursos`, `niveisOrganogramas` — `configuracao.id = X`, ordenado `nivel asc`, campos `separador,digitos` (L131–185). `niveisOrganogramas` também com `configuracao.ano` (L1355).
- `parametroEscrituracao` — `entidade.id`, `exercicio.ano` → `configuracao.id` (plano de contas) (L215).
- `contaContabil` — `configuracao.id`, `tipo = 'ANALITICO'`, `mascara like` (L831, L967, L976).
- `assinatura` — `grupoConfiguracaoAssinatura.id`, `entidade.id`, `assinante.dataInicial/dataFinal`, ordem `assinante.ordem` (L727, L764, L1097, L1191).
- `configuracaoAssinatura` — `id = X` (L753, L1171).
- `entidades` — `id, nome, uf` (L880, L949, L1380).
- `operacoesBancarias.saldosIniciaisBancarios` — primeiro ano por entidade (L884).
- `recursos` — `configuracao.id` (L954).
- `parametroIntegracaoAccessToken` — `accessToken` por `integracaoSistemaDestino` (L1339, L1344).

**Grava ou envia?** `classificar.py` → `so_leitura`. Conferido: o único `Http` é `GET` em `getToken` (L3), que manda o token na URL do tokeninfo da plataforma. Não há POST/PUT/DELETE, notificação nem e-mail.

**Como os exemplos usam** (431 arquivos)
- Mais usadas: `siaficIdentificacao` (191 arqs), `getAssinatura` (180), `configuracoesCloud` (168) + `formatacaoMascara` (160) + `formatarCampo` (166 arqs, 796 chamadas), `geraAssinatura` (75), `geraAssinaturaPorConfiguracao` (64), `formatacoesUtilitarias` (59), `defineAssinatura` (38), `numeracaoDocumentosLotes` (30).
- Padrão de máscara: `anexo-02-resumo-geral-da-despesa/fonte.groovy:60-62` → `configuracoesCloud(p_exercicio)`, `.find{ it.configuracao == "NATUREZA_DESPESA" }`, `formatacaoMascara(...)`, depois `formatarCampo(mascara, numero)` (L318).
- Padrão de assinatura: `anexo-01-demonstrativo-receita-e-despesa-segundo-as-categorias-economicas/fonte.groovy:207-217` → `ordemAcertividadeAssinatura = [:]`, `criterioRegex = ['NOTA','TODAS']`, `getAssinatura(p_assinantes, false, ordemAcertividadeAssinatura, criterioRegex)`. Em notas, `balancete-bancario/fonte.groovy:740` chama `defineAssinatura(linha, ordemAcertividadeAssinatura)` por linha.
- Rodapé: `siaficIdentificacao()` vai num campo `Esquema.caracter` (ex. `anexo-02-resumo-geral-da-despesa/fonte.groovy:3, 14, 327`).

**Armadilhas**
- `configuracoesCloud` devolve **lista** aqui e **mapa** no `custom_utilitarios_formatacoes_contabil`. Usar `lista.find{...}` aqui; `mapa[[configuracao: "X"]]` lá. Trocar um pelo outro dá nulo.
- `configuracoesCloud` pega só a primeira linha (`parar()` em L53). Com vários exercícios no `in (...)`, a ordem decide qual configuração vale.
- `formatacaoMascara` daqui não trata `PLANO_CONTAS` nem `FUNCIONAL` (devolve lista vazia). A versão `custom_` trata `PLANO_CONTAS`.
- `getNivelPlanoContas` (L823) só funciona se `params.configPlanoContasId` vier preenchido. Sem ele, chama `getPlanoContas` com argumentos nomeados (L828, L830), mas `getPlanoContas` é posicional; e o critério seguinte usa `params.configPlanoContasId` (nulo), não a variável calculada. Provável retorno `false`.
- `getAssinatura` altera o mapa recebido (`p_ordemAcertividadeAssinatura[el] = ...`, e `["CONFIGURACAO"]` em L1219). Em L1143 o parâmetro é reatribuído a um mapa novo; o filtro de vazios não volta para quem chamou. Passe o mesmo mapa depois para `defineAssinatura`.
- `defineAssinatura` exige `dataRegistro` na linha (L1265). Sem ela, provável erro de nulo. Datas finais nulas chegam como ano 1800.
- `numeracaoDocumentos*` usam as variáveis implícitas `item` e `indice` do `percorrer`. Itens começando por "-" são ignorados. "10-20-30" usa só "10-20". Devolvem **texto de critério** (com parênteses), não lista.
- `geraAssinatura` sem `codigoAssinatura` monta `grupoConfiguracaoAssinatura.id = 0` → lista vazia, sem erro.
- `configRecursosSTN`: mapa vazio para SP (sempre) e AM até 2024 (L953). UF fora do `switch` → valor nulo. Posições do código variam por UF (PR usa `subTexto(18,4)`).
- `encontraPrefeitura` fica com a **última** entidade que casa a regex; `encontraCamara` com a **primeira**. Heurística por nome; 0 se nada casar.
- `getExercicioImplantacao` faz uma busca por entidade (N consultas).
- Segredos: `getToken` (L2) põe o token na URL; `getChaveAcessoIntegracao` (L1336–1350) **devolve o accessToken** da entidade. Nunca imprimir nem pôr no Esquema. Não havia token literal no código.

---

### custom_utilitarios_formatacoes_contabil

Versão enxuta e "Custom" das funções de máscara. Busca as configurações orçamentárias do exercício e formata números (natureza, recurso, organograma, plano de contas) e documentos (CNPJ, CPF, CEP, telefone). Usada nos relatórios RJ/QDD da base.

**Funções exportadas** (export em L158)

| Função | Parâmetros | Devolve | Linha |
|---|---|---|---|
| configuracoesCloud | exercício | **mapa** chave `[configuracao: "NATUREZA_DESPESA"…]` → `[configuracao, id]` | 1 |
| formatacaoMascara | mapa `[configuracao, id]` (aceita NATUREZA_DESPESA, NATUREZA_RECEITA, RECURSO, ORGANOGRAMA, PLANO_CONTAS) | lista `[digitos, separador]` | 36 |
| formatarCampo | lista de níveis, texto | texto com separadores | 109 |
| formatarCampoPadrao | tipo (CNPJ, CPF, CEP, TELEFONE), texto | texto formatado | 126 |

**Fontes `Dados.*`**: `parametrosOrcamentarios` (`exercicio.ano = X`, L2–7); `nivelNaturezaDespesa`, `nivelNaturezaReceita`, `niveisRecursos`, `niveisOrganogramas`, `nivelConfiguracaoPlanoContas` (todos `configuracao.id = X`, `nivel asc`, campos `separador, digitos`; L41–101).

**Grava ou envia?** `so_leitura`. Conferido: só `busca`.

**Como os exemplos usam** (11 arquivos): `formatacaoMascara` e `formatarCampo` (10 arqs, 38 chamadas cada), `formatarCampoPadrao` (10), `configuracoesCloud` (9).
- `balancete-da-despesa-rj/fonte.groovy:331-335` → `configuracoesCloud(exercicio)` e `formatacaoMascara(configuracoesCloud[[configuracao: "RECURSO"]])`; L396/L443 → `formatarCampo(formatacaoRecurso, d.recurso.numero)`; L427 → `formatarCampoPadrao("CNPJ", ...)`.
- `quadro-de-detalhamento-de-despesa-qdd-pmr/fonte.groovy:164-165`, mesmo padrão.

**Armadilhas**
- Para `PLANO_CONTAS` o mapa de `configuracoesCloud` não tem a chave; o chamador monta `[configuracao: "PLANO_CONTAS", id: <id do plano>]` à mão (provável, via `parametroEscrituracao`).
- `FUNCIONAL` existe no mapa, mas `formatacaoMascara` não trata → lista vazia → `formatarCampo` devolve "".
- `formatarCampoPadrao("TELEFONE")` assume 10 ou 11 dígitos; outros tamanhos saem truncados.
- Nenhum segredo no código.

---

### util_filtro_nivel_conteudo

Monta filtros "por conteúdo de um nível" para organograma, ação e recurso. O usuário escolhe um nível e digita o trecho (ex. "02"); a função calcula a posição na máscara e devolve cláusulas `numero like '___02%'`. Também valida a combinação de parâmetros e suspende com mensagem clara.

**Funções exportadas** (export em L125)

| Função | Parâmetros | Devolve | Linha |
|---|---|---|---|
| organograma | exercício, organogramas selecionados, nível (número), lista de conteúdos (texto numérico) | lista de textos `numero like '...%'` | 1 |
| acao | exercício, ações, nível, lista de conteúdos | idem | 42 |
| recurso | exercício, nível, lista de conteúdos | idem | 81 |
| validaRecurso | recurso, nível, conteúdo | nada; `suspender` em combinação inválida | 113 |

**Fontes `Dados.*`**: `parametrosOrcamentarios` (`exercicio.ano`, `configOrganograma(id)` / `configRecurso(id)`); `niveisOrganogramas` e `niveisRecursos` (`configuracao.id`, campos `nivel, descricao, digitos`); `acoes` (`ppa.quadrienio.inicio <= X and ppa.quadrienio.fim >= X` → `configuracaoAcao(id)`); `niveisConfiguracoesAcoes` (`configuracaoAcao.id`).

**Grava ou envia?** `so_leitura`. Conferido.

**Como os exemplos usam** (1 arquivo): `relacao-de-pagamento-efetuado/fonte.groovy` importa com `Scripts.util_filtro_nivel_conteudo.importar()` (L4) e chama `validaRecurso` (L192), `recurso` (L221), `organograma` (L234), `acao` (L237).

**Armadilhas**
- Devolve **lista** de cláusulas; o chamador junta com `" or "` (provável) e põe entre parênteses.
- Conteúdo com letra → `suspender`. Conteúdo maior que os dígitos do nível → `suspender`.
- Filtro por item e por conteúdo ao mesmo tempo → `suspender` (organograma/ação/recurso).
- `recurso` não valida nível vazio; chame `validaRecurso` antes.
- O filtro usa só `numero like`; precisa ser aplicado na fonte cujo campo se chama `numero` (o próprio cadastro), não direto em despesa.

---

### util_service_layer

Guarda tokens Bearer fixos por id de entidade e devolve o token de uma entidade. Serve para scripts que chamam a API da Betha em nome de outra entidade.

**Funções exportadas** (export em L29)

| Função | Parâmetros | Devolve | Linha |
|---|---|---|---|
| bearerCloud | id da entidade (texto, ex. '134') | texto "Bearer …" | 1 |

**Fontes `Dados.*`**: nenhuma.

**Grava ou envia?** `classificar.py` → `so_leitura` (não faz Http). Mas o único uso é entregar credencial a um script que grava: `realizar-transferencias-entre-entidades-rj/script.groovy:91, 97, 149, 155` → `cabecalho('Authorization', utilitariosService.bearerCloud(...))`. Tratar como parte de script que **grava**.

**Armadilhas**
- **Segredos:** havia 8 tokens Bearer literais (L4, 7, 10, 13, 16, 19, 22, 25), um por entidade. O arquivo local está redigido.
- Chave é texto: `bearerCloud(134)` (número) não acha `[ent: '134']` → erro de nulo (provável).
- Entidade fora da lista → erro de nulo em L27.

---

### sigein_util_contabil

Componente da Custom/SIGEIN com consultas prontas para prestação de contas ao TCE: recursos com campo adicional TCE, alterações orçamentárias (decretos e leis, origem e destino), vigência de conta bancária e conta contábil de conta bancária/consignação via equivalência.

**Funções exportadas** (export em L454)

| Função | Parâmetros | Devolve | Linha |
|---|---|---|---|
| getMapaRecursosComCampoAdicionalTCE | exercício | mapa numeroRecurso → `[numero, descricao, recursoTCE]` | 1 |
| getAlteracoesOrcamentarias | entidade (0 = todas), exercício, dataInicial, dataFinal (datas) | lista de mapas (decreto, lei, tipoMovimentacao ORIGEM/DESTINO, despesa, organograma, funcao, subfuncao, programa, acao, natureza, natureza_tce, recurso, valor, enquadramento…) | 20 |
| checaVigencia_conta_tipoApl | contaBancariaEntidadeId, tipoAplicacaoId, data | booleano | 232 |
| getConfiguracaoPlanoContasId | exercício, entidade | id da configuração do plano, ou "" | 258 |
| getEquivalenciaBanco | exercício, entidade | mapa `[banco, agencia, conta, tipoDeAplicacao, tipo C/A]` → `[mascara]` | 270 |
| getEquivalenciaConsignacoes | exercício, entidade | mapa `[retencao]` → `[mascara]` | 333 |
| getMapaContaContabilCampoAdicionalTCEByMascara | exercício, entidade | mapa `[mascara (19 dígitos)]` → `[conta (9 chars do campo TCE)]` | 354 |
| getContaContabil | entidade, exercício, tipoConta, contaBancariaEntidadeId, tipoAplicacaoId, retencaoDescricao | mapa `[contaContabil: máscara]` | 387 |

**Fontes `Dados.*`**
- `recursos` (`configuracao.exercicios = X`, campo adicional `camposAdicionais.padrao.recursos_tce`).
- `creditoPropostaOrcamentaria` (`creditoOrcamentario.exercicio.ano`, `propostaOrcamentaria.dataSancao` entre as datas; ato de abertura e ato autorizativo).
- `recursos.creditosOrcamentarios`, `recursos.origensCreditosOrcamentarios`, `origensCreditosOrcamentariosVinculos` (`tipo = 'NAO_IDENTIFICADO'`), com `natureza.camposAdicionais.padrao.natureza_tce`.
- `contasBancarias.vigenciasTipoAplicacao`, `contasBancarias.vigencias`.
- `parametroEscrituracao`, `itensEquivalenciasInformados` (descrições 'Contas bancárias (correntes)', 'Contas bancárias (aplicação)', 'Consignações', 'Pagamentos antecipados', item 'Retenção'), `contaContabil`, `contasBancariasEntidades`, `contasBancariasEntidadeExercicio`, `vinculoContaContabil` (`tipo = 'CONTA_BANCARIA'` / `'TIPO_APLICACAO'`), `contaBancariaEntidadeTipoAplicacao`.

**Grava ou envia?** `so_leitura`. Conferido: só `busca`.

**Como os exemplos usam** (6 arquivos)
- `pcg-deliberacao-285-modelo-03-.../fonte.groovy:80` → `getAlteracoesOrcamentarias(0, exercicio, dataInicial, dataFinal)` (idem modelo-04).
- `pcg-deliberacao-285-modelo-21-.../fonte.groovy:81` → `getMapaRecursosComCampoAdicionalTCE(exercicio)`.
- `v-2-vdc-rj3-saldo-bancario-fisico-versus-saldo-bancario-contabil-detalhado:18, 38` → `getContaContabil(...)` (4 chamadas).
- Mais usadas: `getContaContabil` e `getAlteracoesOrcamentarias`.

**Armadilhas**
- `checaVigencia_conta_tipoApl`: no ramo sem tipo de aplicação (L249) testa `dadosVTA` em vez de `dadosV`. Provável erro ou resultado errado quando `tipoAplicacaoId` é vazio.
- `getAlteracoesOrcamentarias` rateia crédito por recurso com `c.valor/c.valor*r.valor` (L187) = `r.valor`. O valor do destino é sempre o do vínculo do recurso.
- Só entram movimentos com `tipo == "DESPESA"` e com proposta sancionada no período; entidade 0 = todas.
- Créditos sem origem saem com `enquadramento "ANULACAO_DOTACAO"` e descrição "Crédito não identificado" por padrão.
- `getMapaContaContabilCampoAdicionalTCEByMascara` (L361): `x?:"" != ""` é lido como `x ?: ("" != "")`; funciona por "verdade" do texto, não por comparação.
- `getContaContabil` chama `getEquivalenciaBanco` e `getEquivalenciaConsignacoes` a cada chamada: caro dentro de laço. Prioridade: vínculo da conta (vinculoContaContabil) e depois equivalência.
- Comentários dizem que há cópias iguais em `util_sigfis_funcoes_2026`; mudanças não se propagam.
- Nenhum segredo no código.

---

### bth.contabil.auxiliar.envio.dados

Auxiliar Betha para enviar lotes ao service layer do Contábil (`con-sl-rest.betha.cloud/contabil/service-layer/v2/api/`) e consultar o resultado. Também consulta as informações de um token na plataforma OAuth.

**Funções exportadas** (export em L70)

| Função | Parâmetros | Devolve | Linha |
|---|---|---|---|
| getInfoToken | texto (token, com ou sem "Bearer ") | mapa JSON de tokeninfo | 3 |
| setEnvioLote | mapa `[host?, url, verbo (GET/POST/PUT/DELETE), jsonLote (lista), tipo (texto p/ log)]` | lista `[codigoRetorno, retornoEnvio]` por lote | 17 |
| getInfoEnvio | mapa `[host?, url, offSet?]` | mapa JSON da resposta | 53 |

**Fontes `Dados.*`**: nenhuma.

**Grava ou envia?** `classificar.py` → **grava**. Conferido: `setEnvioLote` faz `POST` (L32), `PUT` (L33), `DELETE` (L34) no service layer, com `.chaveIntegracao(Variavel.BTH_CONTABIL_CHAVE)` (L24). `getInfoEnvio` faz `GET` (L62–64). `getInfoToken` faz `GET` com o token na URL (L5–9).

**Como os exemplos usam** (1 arquivo): `remanejamento-dos-vinculos-dos-funcionarios-nos-empenhos/script.groovy:448` → `setEnvioLote(tipo: ..., url: "funcionarios-empenhos", verbo: "POST", jsonLote: ...)`; L459/L508 → `getInfoEnvio(...)` para acompanhar. Script de gravação: **nunca** executar no contexto do cliente.

**Armadilhas**
- Lotes de 50 (`collate(50)`, L28) e espera de 1 s por lote (L40): lento em volume grande.
- Imprime o retorno completo de cada lote no log (L44); pode expor dados do cliente.
- Hora do log em `hh` (12 h, sem AM/PM) (L26, L45).
- Depende da variável de ambiente do script `BTH_CONTABIL_CHAVE` (chave de integração). Sem ela, provável 401.
- `getInfoToken` manda o token na URL (fica em logs de servidor).
- Nenhum token literal no código.

---

### bth.contabil.utilitarios.auxiliar.cadastral

Auxiliar Betha que devolve cadastros do Contábil já em mapa, prontos para "join" em memória: recursos, contas bancárias, naturezas de receita/despesa (com hierarquia de até 10 níveis), função, subfunção, despesas da LOA e níveis de recurso.

**Funções exportadas** (export em L1163)

| Função | Parâmetros | Devolve | Linha |
|---|---|---|---|
| getRecursos | exercício (opcional), tipoKey ("numero" ou id) | mapa id/numero → `[numero, descricao, numeroSF, tipo, nivel, marcadores, superavitFinanceiro, recursoSuperavitFinanceiroAutomatico]` | 2 |
| getRecursosSF | exercício (opcional) | mapa idRecursoSF → dados do recurso + `numeroSF, descricaoSF, tipoSF, nivelSF, marcadoresSF` | 34 |
| getContasBancarias | entidade (obrigatória), ids de conta-entidade (texto "1,2", opcional) | mapa id → `[descricao, numeroConta, digitoConta, banco, agência…]` | 69 |
| getNaturezasReceita | exercício (opcional) | mapa id → `[numero, descricao, nivel, tipo, marcadores]` | 106 |
| getNaturezasDespesa | exercício (opcional) | idem para despesa | 133 |
| getNaturezasDespesaNiveis | exercício | mapa id → `[nivel, numero, descricao, naturezaNivel1..naturezaNivel10 (cada [tipo, numero, descricao])]` | 160 |
| getFuncao | exercício | mapa id → `[numero, descricao]` | 1017 |
| getSubFuncao | exercício | mapa id → `[numero, descricao]` | 1041 |
| getDespesas | exercício (opcional) | mapa idDespesa → ~38 campos (natureza, função, subfunção, ação, programa, organograma e pai, LOA/LDO/PPA) | 1065 |
| getRecursosNiveis | exercício | mapa nivel → `[nivel, digitos, digitosAteNivel, descricao]` | 1134 |

**Fontes `Dados.*`**: `recursos` (`configuracao.exercicios = X` ou `configuracao.emUso = true`); `contasBancariasEntidades` (`entidade.id`, `id in (...)`); `naturezasReceitas`, `naturezasDespesas` (`configuracao.exercicios = X` ou `configuracao.id is not null`; a de níveis pede `naturezaDespesaPai` encadeado 9 vezes); `funcao`, `subfuncao` (`configuracao.exercicios`); `despesaOrcamentaria` (`situacao not in ('EM_EXCLUSAO','EXCLUIDA')` e `parametroOrcamentario.exercicio.ano = X`); `niveisRecursos` (`configuracao.ano = X`, `nivel asc`).

**Grava ou envia?** `so_leitura`. Conferido: só `busca`.

**Como os exemplos usam** (17 arquivos): `getRecursos` (13), `getNaturezasDespesa` (9), `getRecursosNiveis` (6), `getDespesas` (6), `getSubFuncao` (6), `getNaturezasReceita` (5).
- `anexo-10-comparativo-da-receita-orcada-com-arrecadada/fonte.groovy:71-72` → `getRecursos(p_exercicio, "numero")` e `getRecursosNiveis(p_exercicio)` para mostrar recurso por nível.
- `anexo-02-resumo-geral-da-despesa/fonte.groovy:76` → `getNaturezasDespesa(...)`.
- `prestacao-de-contas-siope-2023/fonte.groovy:85-88` → receita, subfunção e despesas.

**Armadilhas**
- Sem exercício, `getNaturezasReceita/Despesa` usam `configuracao.id is not null` (todas as configurações) e `getDespesas` traz **todos os anos**: pesado.
- `getRecursos` com `tipoKey` diferente de "numero" usa o **id**; com "numero", recursos de configurações diferentes com o mesmo número colidem (fica o primeiro).
- `getRecursosSF` lê `nivel` (L53), `tipoSF` (L57) e `nivelSF` (L58), mas esses campos não estão em `camposRecursos` (L38–39): provável nulo.
- `getContasBancarias` sem entidade gera `entidade.id = ` vazio: provável erro de critério.
- `getRecursosNiveis` acumula `digitosAteNivel`, útil para `numero.esquerda(digitosAteNivel)`.
- `getNaturezasDespesaNiveis` é longo (L160–1015) só para subir a árvore; prefira-o a montar a hierarquia à mão.
- Nenhum segredo no código.

### bth.contabil.utilitarios.encerramento.inicio

Funções de apoio dos scripts de **encerramento e início de exercício** (as "fases").
Busca plano de contas, contas contábeis do exercício, configurações de conta corrente, relacionamentos de contas e de recursos entre exercícios.
Só lê. Importa `utilitarios_contabil_cloud` (linha 8) para achar a configuração de recursos.

**Funções exportadas** (`Scripts.exportar`, linha 165)

| Função | Linha | Parâmetros | Devolve |
|---|---|---|---|
| `inverteTipoLancto` | 10 | texto `"D"`/`"C"` | `"C"` se recebeu `"D"`; senão `"D"` |
| `getMultiploRoteiro` | 14 | mapa `[roteiro: lista, saldoInvertido: x]` | a lista `roteiro`, com `saldoInvertido` gravado em `roteiro[0]` |
| `getPlanoContas` | 20 | `idEntidade, exercicio` (posicionais) | id da configuração do plano de contas, ou `null` |
| `getConfigContaCorrenteComponente` | 25 | `idEntidade, anoExercicio` | mapa `[lote, descricao, componente] -> [idComponente]` |
| `getConfigContaCorrente` | 39 | `idEntidade, anoExercicio` | mapa `[lote, descricao] -> [idConfiguracao]` |
| `getContasContabeis` | 51 | mapa `[exercicio, entidade]` | mapa `mascara -> [id, mascara, tipo, mascaraFormatada, descricao, nivel]` |
| `getContasRelacContaCorrente` | 72 | mapa `[idPlanoContas, exercicio, entidade]` | mapa `mascaraReduzida -> lista de [mascaraReduzida, lote, descricao]` (groupBy) |
| `getRelacRecursos` | 87 | mapa `[exercicio]` | mapa `numero do recurso de origem -> [numero: recurso de destino]`, ordenado pela chave |
| `revendaContexto` | 118 | nenhum | nome da revenda da entidade do contexto, ou `"N/A"` |
| `getRelacConta` | 122 | `p_exercicio, p_entidade, p_pl` (posicionais) | mapa `mascara de origem -> [id, mascara, descricao, tipo, nivel]` da conta de destino |
| `contasCorrentesComponentes` | 142 | mapa `[entidade, idPlanoContas, exercicio]` | mapa `lote -> descricao -> lista [posicao, descricao]` ordenada por posição |
| `retornaIdPorMascaraConta` | 156 | `arrayMascara` (lista), `planoContasId`, `delimitador='%'`, `tipo='ANALITICO'` | lista de ids de `contaContabil` |

**Fontes `Dados.*`**
- `contabilidade.v1.parametroEscrituracao` — `entidade.id`, `exercicio.ano`; campo `configuracao.id` (linha 21).
- `contabilidade.v1.configuracaoContaCorrenteComponentes` — `configuracao.entidade.id`, `configuracao.exercicio.ano`, `configuracao.configuracao.id` (plano); campos `componente(id, descricao)`, `posicao`, `configuracao(id, lote, descricao)` (linhas 31, 44, 143).
- `contabilidade.v1.contasContabeisExercicios` — `exercicio.ano`, `entidade.id`; ordena por `id desc` (linha 53).
- `contabilidade.v1.configuracaoContaCorrenteMascarasContas` — plano, exercício, entidade; campos `configuracao(lote, descricao)`, `mascaraReduzida` (linha 78).
- `contabilidade.v1.relacionamentoRecurso` — `recursoDestino.configuracao.id`, e `recursoOrigem.configuracao.id` só quando a configuração de recursos não mudou de um ano para o outro; ordena por `recursoDestino.superavitFinanceiro asc` (linhas 92–103).
- `suite.licenciamento.v1.entidades` — `id = contextoExecucao.idEntidade`; campo `revenda.nome` (linha 119).
- `contabilidade.v1.relacionamentoContaContabil` — **sem critério**; filtra exercício, entidade e plano de destino em memória (linhas 124–129).
- `contabilidade.v1.contaContabil` — `mascara like ... and tipo in (...) and configuracao.id = ...` (linha 159).

**Grava ou envia?** Não. `classificar.py` = so_leitura; li o código e só há `busca`.

**Como os exemplos usam**
- `1-1-inscricao-de-saldos-iniciais-remanescentes-do-exercicio-anterior-2023-parte-1-sp/script.groovy`: importa como `EncerramentoUtil` (linha 80); `getPlanoContas` do ano anterior e do atual (102–103); `getRelacRecursos` (105); `getContasRelacContaCorrente` (107); `getContasContabeis` (351); `getConfigContaCorrenteComponente`/`getConfigContaCorrente` (415–416).
- `1-encerramento-da-execucao-de-subempenhos-conta-corrente-7-empenho-e-sfinge/script.groovy`: `getPlanoContas` (18) e as duas `getConfig*` (25–26).
- Mais usadas (arquivos): `getPlanoContas` 194, `getConfigContaCorrente` 177, `getConfigContaCorrenteComponente` 177, `inverteTipoLancto` 140, `getContasRelacContaCorrente` 34, `getContasContabeis` 31, `getRelacRecursos` 26, `getRelacConta` 16, `getMultiploRoteiro` 11, `contasCorrentesComponentes` 6. `revendaContexto` e `retornaIdPorMascaraConta`: 0.

**Fluxo das fases** (ver também `gerar.arquivo` abaixo): cada script de fase recebe `entidade`, `exercicio`, `idFase` (o 1-1 lê `parametros.idFase`, linha 98).
Ele usa este componente para descobrir o plano de contas e as configurações de conta corrente do exercício **novo**, mapeia contas e recursos do ano anterior para o novo e monta em memória os lançamentos (itens D/C e contas correntes).
`inverteTipoLancto` serve para gerar a contrapartida (estorno/encerramento) de um saldo.

**Armadilhas**
- `getPlanoContas` devolve `null` se a entidade não tem parâmetro de escrituração no exercício. `getConfigContaCorrente*` então monta `configuracao.configuracao.id = null` no critério (provável erro ou lista vazia).
- `getContasContabeis`, `getContasRelacContaCorrente` e `getRelacRecursos` usam variáveis sem `def` (`map`, `fonteConta`, `criterioFonte`, `idConfiguracaoRecursos`…): ficam no binding do script e podem colidir com nomes do script chamador (provável).
- `getContasContabeis` ordena por `id desc` e guarda só a primeira ocorrência de cada máscara: fica a de **maior id**.
- `getRelacRecursos` faz `.find{...}.id?:0` sem `?.` antes de `.id` (linhas 91–92): se não existir configuração "RECURSO" no ano, dá erro de nulo (provável). A regra muda conforme a configuração de recursos do ano anterior ser igual à do ano atual (comentário CON-117471, linha 99).
- `getRelacConta` busca **toda** a fonte `relacionamentoContaContabil` e filtra em memória: lento em bases grandes.
- `retornaIdPorMascaraConta` usa `%` como curinga padrão; nos critérios Betha dos exemplos o curinga é `*` (ex.: `like '115*'`). Provável que precise passar `'*'`. Não é usada nos exemplos.
- `inverteTipoLancto(null)` devolve `"D"`.
- `getMultiploRoteiro` altera o mapa recebido (efeito colateral).
- Sem segredos no código.

---

### bth.contabil.encerramentoinicio.gerar.arquivo

Gera os arquivos CSV que os scripts de fase entregam como resultado: `lancamentos<n>.csv`, `itens<n>.csv` e `contasCorrentes<n>.csv`.
Define nomes, cria os `Arquivo`, escreve os cabeçalhos e as linhas.
A revisão lida tem um bloco "v2" (linhas 102–148) que acrescenta a coluna `idsConfiguracao` no arquivo de itens.

**Funções exportadas** (`Scripts.exportar`, linha 151)

| Função | Linha | Parâmetros | Devolve / faz |
|---|---|---|---|
| `lancamentoArquivoNome`, `itensArquivoNome`, `contasCorrentesArquivoNome`, `resultadoArquivoNome` | 9, 13, 17, 21 | nenhum | `"lancamentos"`, `"itens"`, `"contasCorrentes"`, `"resultado"` |
| `arquivoLancamento`, `arquivoItem`, `arquivoContaCorrente` | 26, 31, 36 | `nome` (texto), `variavel` (nº do lote) | mapa `[nome: "<nome><n>.csv", arquivo: Arquivo.novo(nome)]` |
| `cabecalhoLancamento` | 43 | `csv` (Arquivo) | escreve `codigoLancto,historico` |
| `cabecalhoItens` | 48 | `csv` | escreve `codigoItem,codigoLancto,tipo,valor,par,codigoConta` |
| `cabecalhoContasCorrentes` | 53 | `csv` | escreve `codigo,codigoItem,codigoLancto,idConfiguracao,tipo,valor,componente` |
| `cabecalhoItensSaldoInicial` | 60 | `csv` | escreve `codigoItem,tipo,valor,codigoConta,historico` |
| `cabecalhoContasCorrentesSaldoInicial` | 65 | `csv` | escreve `codigo,codigoItem,idConfiguracao,tipo,valor,componente` |
| `escreverArquivo` | 75 | mapa `[elementos: mapa, arquivo: Arquivo]` | escreve uma linha (ver armadilhas) |
| `cabecalhoItensV2` | 108 | `csv` | cabeçalho de itens + `idsConfiguracao` |
| `indexarIdsConfiguracao` | 115 | lista de contas correntes (mapas com `codigoLancto`, `codigoItem`, `idConfiguracao`) | mapa `"codigoLancto\|codigoItem" -> lista de ids` sem repetição, crescente |
| `escreverItemV2` | 131 | mapa `[elementos: item, arquivo, indice]` | escreve a linha do item com `"[id1,id2]"` no fim (`"[]"` se não houver) |
| `usarIdsConfiguracao` | 146 | número `quantidadeArquivosContasCorrentes` | `true` se ≥ 5 (`LIMITE_ARQUIVOS_CONTAS_CORRENTES_IDS`, linha 143) |

**Fontes `Dados.*`**: nenhuma.

**Grava ou envia?** Não grava em API. Só cria arquivos de resultado (`Arquivo.novo`, linhas 28/33/38). `classificar.py` = so_leitura.

**Como os exemplos usam** (176 scripts importam, todos como `ArquivoUtil`)
- `1-1-inscricao-...-2023-parte-1-sp/script.groovy`: importa (79); itens em lotes de 1000 (`collate(1000)`, 559–574) com `arquivoItem` + `cabecalhoItensSaldoInicial` + `escreverArquivo`; contas correntes idem (594–609); no fim monta `Metadados.json` com `JSON.escrever` (611–627).
- `1-encerramento-da-execucao-de-subempenhos-conta-corrente-7-empenho-e-sfinge/script.groovy`: `arquivoLancamento` + `cabecalhoLancamento` (179–181), `arquivoItem` + `cabecalhoItens` (352–354), `arquivoContaCorrente` + `cabecalhoContasCorrentes` (371–373); `Metadados.json` montado com `escrever.json` (395+).
- Uso (arquivos): `itensArquivoNome`, `contasCorrentesArquivoNome`, `arquivoItem`, `arquivoContaCorrente`, `escreverArquivo` = 176; `lancamentoArquivoNome`, `arquivoLancamento`, `cabecalhoLancamento`, `cabecalhoItens`, `cabecalhoContasCorrentes` = 145; `*SaldoInicial` = 31. `resultadoArquivoNome` e **todas as funções v2** = 0.

**Fluxo das fases (176 scripts)**
1. Lê parâmetros `entidade`, `exercicio`, `idFase`; pega `protocolo = contextoExecucao.idProtocolo`.
2. Com `encerramento.inicio`, descobre plano de contas e configurações de conta corrente; com as fontes do Contábil (ex.: `balanceteDinamico`, `balanceteDinamicoContaCorrenteComSaldo` no 1-1) calcula saldos.
3. Monta em memória lançamentos → itens (D/C, valor, conta) → contas correntes (com componentes).
4. Divide em lotes de 1000 linhas e grava um CSV por lote: `lancamentos<n>.csv`, `itens<n>.csv`, `contasCorrentes<n>.csv`. Fases de **saldo inicial** não têm arquivo de lançamentos e usam os cabeçalhos `*SaldoInicial`.
5. Cada arquivo entra numa lista `metadados` com `tipo` `LANCAMENTOS`, `ITENS` ou `CONTAS_CORRENTES` e vai para `Resultado.arquivo`.
6. Grava `Metadados.json` com `versao`, `arquivos`, `quantidadeArquivos*`, `exercicio`, `configuracaoPlanoContas`, `fase` e `protocolo`.
7. Provável: o processo de encerramento/início do Contábil lê esses arquivos pelo protocolo e faz os lançamentos. O script em si não grava.
8. Nos scripts mais novos, o corpo fica num `try` e o `catch` chama `notifica.execucao` (ver abaixo) e `suspender`.

**Armadilhas**
- `escreverArquivo` (75–100): se `elementos.componentes` é lista **vazia**, `!(... ?: null)` é verdadeiro e cai no ramo simples: `values().join(',')` escreve também a lista vazia (`[]`) na linha (provável). O ramo "sem componentes" (`"codigo,valor\n"`, linha 96) quase nunca roda.
- No ramo com componentes, o laço para na chave `componentes` (`break`, linha 83): campos **depois** dela no mapa somem. A ordem das chaves do mapa define a ordem das colunas.
- Os componentes vão numa célula entre aspas com `\n` **literal** (barra + n, linha 88), não quebra de linha real.
- Nada é escapado: vírgula ou aspas em `historico` quebram o CSV (provável).
- `linha` e `componentes` não têm `def` (variáveis globais do script).
- `Arquivo.novo(nome)` sem tipo, e cada linha vai inteira num `escrever`. Já o `vdc.script` usa `Arquivo.novo(..., 'csv', ...)` e escreve campo a campo. Não misture os dois estilos.
- Bloco v2: comentário diz que o backend **rejeita** a coluna `idsConfiguracao` quando `quantidadeArquivosContasCorrentes` < 5 (linhas 140–142) e que `JSON.escrever` não funciona dentro do módulo ("Recurso indisponível", linha 135). O comentário da linha 128 traz um exemplo com valores numéricos (não reproduzo).
- Sem segredos.

---

### bth.contabil.utilitarios.escrever.json

Monta JSON concatenando texto, peça por peça.
Era usado para o `Metadados.json` das fases antes do uso de `JSON.escrever`.

**Funções exportadas** (`Scripts.exportar`, linha 64). Todas recebem e devolvem **texto** (o JSON parcial).

| Função | Linha | Parâmetros | Acrescenta |
|---|---|---|---|
| `iniciaJSON` | 4 | nenhum | `" { "` (novo texto) |
| `finalizaJSON` | 8 | `json` | `" } "` |
| `separador` | 11 | `json` | `" , "` |
| `atributo` / `objetoAtributo` / `objeto` | 16 / 38 / 29 | `nome, json` | `"nome" :` |
| `atributoTexto` / `objetoAtributoTexto` | 23 / 45 | `valor, json` | `"valor"` + 2 espaços |
| `atributoInteiro` / `objetoAtributoInteiro` | 26 / 48 | `valor, json` | valor cru |
| `atributoNumero` / `objetoAtributoNumero` | 19 / 41 | `valor, json` | `Numeros.arredonda(valor, 2) + 0.00` |
| `iniciaObjeto` / `finalizaObjeto` | 32 / 35 | `json` | `{` / `}` |
| `lista` / `finalizaLista` | 51 / 54 | `nome, json` / `json` | `"nome" : [` / `]` |
| `iniciaAtributoLista` / `finalizaAtributoLista` | 57 / 60 | `json` | `{` / `}` |

**Fontes `Dados.*`**: nenhuma. **Grava ou envia?** Não (so_leitura, confirmado).

**Como os exemplos usam**
- `1-encerramento-da-execucao-de-subempenhos-conta-corrente-7-empenho-e-sfinge/script.groovy` (395–430): `iniciaJSON`, `atributo` + `atributoInteiro` para `versao` e quantidades, `lista("arquivos")` com `iniciaAtributoLista`/`atributoTexto` por arquivo.
- 160 scripts importam, mas só 30 chamam alguma função. Mais usadas: `separador` e `atributo` (328 chamadas), `atributoInteiro` (238), `atributoTexto` (90). Os demais importam e já usam `JSON.escrever` (ex.: 1-1, linha 626).

**Armadilhas**
- Não escapa aspas nem barras em `atributoTexto`: texto com `"` gera JSON inválido.
- A ordem e as vírgulas ficam por conta de quem chama.
- `atributoNumero` falha com `null` (`BigDecimal.valueOf(null)`) (provável).
- Em script novo, prefira `JSON.escrever(mapa)` no script principal (dentro de módulo pode não estar disponível, conforme comentário do `gerar.arquivo`).

---

### bth.contabil.utilitarios.notifica.execucao

Avisa a Betha quando um script dá erro: monta uma mensagem e a **envia para um espaço do Google Chat** por webhook, ou só imprime no log.

**Funções exportadas** (`Scripts.exportar`, linha 56)
- `setMsgError` (linha 2) — parâmetro: **mapa** `[tipo: texto, exercicio: número, mensagem: texto opcional, isMsgApp: booleano]`. Não devolve valor útil.

**O que `setMsgError` faz, exatamente**
1. Linha 5: busca a entidade do contexto em `Dados.contabilidade.v1.entidades` (`id = contextoExecucao.idEntidade`; campos `id, uf, nome`).
2. Linhas 6–8: monta o texto: `tipo`, `exercicio`, "Ocorreu um erro durante a execução do script", `id - nome/UF` da entidade, a `mensagem` (se houver) e o link `https://consulta-execucoes.plataforma.betha.cloud/#/<idProtocolo>`.
3. Se `isMsgApp` for verdadeiro (linha 10): cria `[text: mensagem]` (12–14), escolhe a URL do webhook num `switch` por `tipo` e, para `INICIO`, também por `uf` (linhas 16–44), e faz `Http.servico(urlChat).cabecalho('Content-Type', ...).POST(JSON.escrever(mensagemChat))` (linhas 46–48). **Isto envia dados para fora (Google Chat).**
4. Se `isMsgApp` for falso: só `imprimir "MSG ERRO: ..."` (linha 51).

**Fontes `Dados.*`**: `contabilidade.v1.entidades` (linha 5).

**Grava ou envia?** **Envia.** `classificar.py` acusa a linha 48 (`.POST(`). Não grava dados do Contábil, mas manda nome e UF da entidade e o protocolo para um chat externo.

**Como os exemplos usam** (54 arquivos)
- `1-inscricao-de-saldos-iniciais-remanescentes-do-exercicio-anterior-2024-parte-1-mg/script.groovy` (708–711): dentro do `catch`, `importar` e `setMsgError(tipo: "INICIO", isMsgApp: true, exercicio: ...)`, depois `suspender(...)`.
- `balancete-da-despesa/fonte.groovy` (3016): `setMsgError(tipo: "BALANCETE-DESP", isMsgApp: false)` (só imprime).
- Tipos usados: `VDC` 24, `SIOPE` 5, `INICIO` 5, `SIOPS`/`MSC`/`REINF`/`SICONFI-*` 3 cada, `TRANSPARENCIA` 1, `BALANCETE-DESP` 1. `isMsgApp: true` em 53 dos 54.

**Armadilhas**
- `classificar.py` **não enxerga** o envio quando ele está no componente: os scripts de fase que chamam `setMsgError(isMsgApp: true)` saem "so_leitura" (testei o de MG 2024 parte 1). Para a regra "nunca executar no cliente script que grava/envia", trate `setMsgError` com `isMsgApp: true` como envio. Sugestão: incluir `setMsgError` nos padrões do classificador.
- Executar no contexto do cliente um script desses que **falhe** manda mensagem para os espaços de chat da Betha com o nome da entidade.
- Se o `tipo` não estiver no `switch` (ou `INICIO` com UF fora da lista: só SC, PR, RS, RJ, MG, SP, ES, MT, MS, BA, AL, AC, AM), `urlChat` não é definida e o `Http.servico` falha (provável). Isso acontece dentro do `catch` do chamador e pode esconder o erro original.
- **Segredos:** havia 27 URLs de webhook com `key=` e `token=` (linhas 17–43). Foram mascarados como `<REDIGIDO>` antes da leitura. Os ids dos espaços de chat ficaram no arquivo.

---

### util.log

Gera relatórios de inconsistências: um TXT simples e um **HTML interativo** (painel com abas, gráficos e marcação de "resolvido").
Usado por scripts de geração de arquivos (MSC/SICONFI) para mostrar as validações.

**Funções exportadas** (`exportar(...)` sem `Scripts.`, linha 1663). Os nomes exportados diferem dos internos:

| Nome exportado | Interno (linha) | Parâmetros | Devolve / faz |
|---|---|---|---|
| `salvar` | `commit` (9) | nenhum | `Resultado.arquivo(logFile, 'INCONSISTENCIAS.txt')` |
| `montaLog` | `montaArquivoLog` (13) | `nomeArquivo` (texto), `listaLogs` (lista de mapas) | escreve no `log.txt` uma linha por item: `TIPO:[AVISO/ERRO] - MSG:[...] - SOLUCAO:[...]` |
| `insereLogHtml` | 980 | `idEntidade`, `nomeArquivo`, `listaLogs` | acumula em `listaArquivos` (sem repetir `msg`) |
| `montaLogHtml` | 992 | `validadorTCE` (texto), `mapaParametrosHtml` (mapa) | monta todo o HTML no arquivo `logHtml` |
| `salvarHtml` | 1655 | `validadorTCE` | `Resultado.arquivo(logHtml, 'validacoes_<validador>_<dd-MM-yyyy>_<HH-mm>.html')` |
| `salvarTextoHtml` | 1651 | nenhum | o HTML como texto |
| `salvarArquivoHtml` | 1647 | nenhum | o `Arquivo` do HTML |

Formato de cada item de `listaLogs`: `[tipoMsg: 'A' (aviso) ou 'E' (erro), msg, solucao?, link?, sistema?]`.
`mapaParametrosHtml` precisa de `Entidade`, `Ano`, `Assunto` e (com mais de um arquivo) `Mes`, cada um `[nome:, valor:]`.

**Fontes `Dados.*`**: `contabilidade.v1.entidades` (`id = ...`, campo `nome`; linhas 52, 1137 e 1350).

**Grava ou envia?** `classificar.py` = so_leitura, mas lendo:
- Linha 39–42 (`geraUUID`): `Http.servico('https://www.uuidgenerator.net/api/').caminho('version1').GET()` — **chamada a serviço externo** a cada `montaLogHtml`.
- O HTML gerado traz JavaScript que, ao ser **aberto no navegador**, faz `$.get`, `$.post` (linha 519) e `$.put` (linha 583) em `http://betha-pdc-prevalidacoes.herokuapp.com/api/arquivo/...` com UUID, contagens e a "chave" (parâmetros da execução). É o navegador de quem abre, não o script.
- O `POST` do lado Groovy para essa API (e para um IP interno) está **comentado** (linhas 1615–1643).
- Não grava dados do Contábil.

**Como os exemplos usam** (24 arquivos; sempre `insereLogHtml` + `montaLogHtml` + `salvarHtml`)
- `gerar-arquivo-siconfi-msc-2021/script.groovy` (756–776): converte as validações para `[tipoMsg, msg, sistema, link, solucao]`, monta `parametrosHTML` e chama as três funções.
- Também `gerar-arquivo-siconfi-msc-2019` e `-2020` (linhas 673 e 728 aprox.).

**Armadilhas**
- Estado global do módulo (`logFile`, `logHtml`, `html`, `listaArquivos`, linhas 1–7): chamar `montaLogHtml` duas vezes na mesma execução duplica o HTML (provável).
- Se `uuidgenerator.net` estiver fora do ar, `montaLogHtml` falha (provável). A API Heroku do painel provavelmente não existe mais; o HTML abre, mas contagens/"resolvidos" não persistem (provável).
- `Assunto.valor` é percorrido com `.each` (linha 68). Se vier texto em vez de lista, junta letra por letra; afeta só `nomeArquivoHTML`, usado apenas no código comentado.
- `msg` e `solucao` entram no HTML sem escape.
- Carrega scripts/imagens de CDNs externos (canvasjs, cdn.betha.cloud, i.ibb.co, fontawesome).
- Sem segredos.

---

### vdc.script

Esqueleto das **VDC** (verificações de dados contábeis).
`resolver` padroniza os parâmetros; `anexar` gera o resultado da verificação: `Resultado.json` (passou ou não) e `Relatorio.csv` (as inconsistências).

**Funções exportadas** (`Scripts.exportar`, linha 82)
- `resolver` (linha 5) — recebe o mapa `parametros` do script. Devolve mapa `[exercicio, entidadeId, dataInicial, dataFinal (texto yyyy-MM-dd), planoContasId]`. `entidadeId` cai para `contextoExecucao.idEntidade` se não houver parâmetro `entidade`. Se `params.imprimir`, imprime os parâmetros.
- `anexar` (linha 22) — recebe mapa `[titulo, validacao, correcao?, nomeCampoDescricao?, nomeCampoValor?, inconsistencias: lista]`. Cada inconsistência: `[descricao, valor, detalhes (mapa ou texto)]`. Não devolve valor; publica dois arquivos.

**Fontes `Dados.*`**: nenhuma direta. Usa `utilitarios_contabil_cloud.getPlanoContas` (linhas 1 e 11) e `vdc.tipos.isMapa` (linhas 3 e 62).

**Grava ou envia?** Não. Só `Arquivo.novo` + `Resultado.arquivo` (32–34, 46–75). so_leitura confirmado.

**Como uma verificação é montada** (padrão dos 50 scripts que chamam `anexar`)
1. Importa `vdc.script`, `vdc.numeros`, e, se precisar, `vdc.fonte.dados` e `vdc.criterios`.
2. `params = script.resolver(parametros)`; `inconsistencias = []`.
3. Busca dados com `fonteDados.<fonte>().busca(criterio: ..., parametros: fonteDados.pathParams<Fonte>_GET(params))`; os critérios saem de `criterios.between(...)`, `orLike`, `paginarIn`.
4. Para cada problema: `inconsistencias << [descricao:, valor:, detalhes: [rótulo: valor, ...]]`, com valores formatados por `numeros.formata`.
5. `script.anexar([titulo:, validacao:, correcao:, inconsistencias:])`. O `Resultado.json` traz `sucessoValidacao` = `false` se houver inconsistência.
- Exemplo: `vdc-g1-2021-verifica-qualidade-do-conteudo-dos-contas-correntes-da-msc-matriz-de-saldos-contabeis/script.groovy` (imports 1–5, `resolver` 7, `paginarIn` 11, `registroContabil().busca` + `pathParamsRegistroContabil_GET` 20–23, `anexar` 50).
- Exemplo: `v-2-vdc-rj3-saldo-bancario-fisico-versus-saldo-bancario-contabil-detalhado/script.groovy` (`resolver` 5, inconsistências 137–175, `anexar` 193 com `nomeCampoDescricao`/`nomeCampoValor`).

**Armadilhas**
- `resolver` exige `exercicio`, `dataInicial` e `dataFinal` nos parâmetros; sem eles dá erro de nulo (linhas 6–9).
- No CSV, vírgula vira `[@]` e quebra de linha vira `[@@]` (linhas 37–43); a tela da VDC provavelmente desfaz isso.
- `valor` recebe um espaço no fim (linha 62). Se `descricao`/`valor` forem vazios, usa a primeira chave/valor do mapa (61–62).
- `detalhes` sem valor vira "Sem detalhes"; mapa vira `chave: valor[@@]...` (64–68).
- Alguns exemplos passam `inconsistencias.collate(1000)[0]` para limitar o tamanho.
- Sem segredos.

---

### vdc.numeros

Formata números para texto (milhar e decimais).

**Funções exportadas** (linha 5)
- `formata` (linha 1) — `numero`, `casasDecimais = 2`, `truncar = true`, `incluirMoeda = false`. Devolve texto via `sprintf("%,.2f")`, com `R$ ` opcional. Por padrão **trunca** (`Numeros.trunca`), não arredonda.

**Fontes**: nenhuma. **Grava?** Não.

**Uso**: 47 arquivos; ex.: `v-2-vdc-rj3-...-detalhado/script.groovy` linhas 189–191 (`numeros.formata(BigDecimal.valueOf(...))`); `vdc-g1-2021-...` linha 33.

**Armadilhas**
- `sprintf` usa o locale do servidor: separadores podem sair no padrão americano (`1,234.56`) (provável). Os exemplos escrevem "R$" à mão antes.
- `BigDecimal.valueOf(numero)` falha com `null` quando `truncar = true` (provável).

---

### vdc.fonte.dados

Atalhos para as fontes `Dados.contabilidade.v1.*` que pedem **parâmetros de caminho** e para montar esses parâmetros a partir do retorno de `vdc.script.resolver`.

**Funções exportadas** (`Scripts.exportar`, linha 74)
- Sem parâmetro, devolvem a **fonte** (não os dados): `fonteDadosContabilidade` (2, `Dados.contabilidade.v1`), `registroContabil` (6), `validacaoExecucaoItem` (10), `contaCorrenteRegistroContabil` (14), `componenteContaCorrenteRegistroContabil` (18), `balanceteDinamico` (22), `balanceteDinamicoContaCorrente` (26), `balanceteDinamicoContaCorrenteResumido` (30), `documentosEscriturados` (34), `configuracaoContaCorrente` (38), `configuracaoContaCorrenteMascarasContas` (42).
- Recebem o mapa de `resolver` e devolvem o mapa `parametros:` da busca:
  - `pathParamsRegistroContabil_GET` (46), `pathParamsContaCorrenteRegistroContabil_GET` (50), `pathParamsDocumentosEscriturados_GET` (66), `pathParamsConfiguracaoContaCorrente_GET` (70) → `[exercicio, entidadeId, configuracaoPlanoContasId]`.
  - `pathParamsBalanceteDinamico_GET` (54), `pathParamsBalanceteDinamicoContaCorrente_GET` (58), `pathParamsBalanceteDinamicoContaCorrenteResumido_GET` (62) → os mesmos + `dataInicial`, `dataFinal`.

**Fontes**: as listadas acima; o critério fica com quem chama.

**Grava?** Não.

**Uso** (36 arquivos): mais chamadas `registroContabil()` + `pathParamsRegistroContabil_GET` (14), `balanceteDinamico()` + `pathParamsBalanceteDinamico_GET` (5). Ex.: `vdc-g1-2021-...` linhas 20–23.

**Armadilhas**
- É o jeito confirmado de passar `exercicio`, `entidadeId` e `configuracaoPlanoContasId` para `registroContabil` e `dataInicial`/`dataFinal` (yyyy-MM-dd) para `balanceteDinamico*`. Útil para fontes novas.
- `componenteContaCorrenteRegistroContabil` e `configuracaoContaCorrente` não têm função `pathParams` própria; use a de mesmos parâmetros (provável).
- Sem segredos.

---

### vdc.criterios

Monta pedaços de critério de busca: intervalo, vários `like` e `in` paginado para listas grandes.

**Funções exportadas** (`Scripts.exportar`, linha 66)
- `between` (3) — `nomeColuna, valorInicial, valorFinal, inclusive = true` → texto `col >= 'a' and col <= 'b'`. Põe aspas só se o valor for texto (`vdc.tipos.isTexto`).
- `andLike` (46), `orLike` (50), `andNotLike` (54), `orNotLike` (58) — `coluna`, `valores` (lista) → `(col like 'v1' or col like 'v2')`. O curinga `*` vem de quem chama.
- `paginarIn` (12) — `coluna, valores (lista), clausula = "in", pegarCaracteres = 1, direcao = "esquerda", tamanhoLote = 400, tamanhoPagina = 600` → **lista de mapas** `[filtro, pesquisa, direcao, clausula, valorClausula]`. Agrupa os valores pelo prefixo, monta `col like 'prefixo*' and col in (...)` por grupo; grupo maior que `tamanhoLote` é subdividido com prefixo maior.

**Fontes**: nenhuma. **Grava?** Não.

**Uso** (35 arquivos; chamadas): `between` 16, `orLike` 11, `paginarIn` 9, `andNotLike` 6. Ex.: `vdc-g1-2021-...` linha 11 (`paginarIn` com `"not in"`) e linha 20 (`between("data", ...)`).

**Armadilhas**
- Linha 28: `groupBy { direcao = 'esquerda' ? ... : ... }` é **atribuição**, não comparação. Sempre agrupa pela esquerda e sobrescreve `direcao` com o último prefixo; o `direcao` devolvido no mapa não é confiável.
- Linha 32: a chamada recursiva passa `300` como `direcao` e `300` como `tamanhoLote`; `tamanhoPagina` volta ao padrão 600 (provável troca de argumentos).
- `montaIn` (15–17) põe todo valor entre aspas e troca `[`/`]` por `(`/`)` na lista inteira: valor que contenha colchete é alterado.
- Com `pegarCaracteres = 0` não agrupa: só pagina (19–26).
- Sem segredos.

---

### util_sigfis_funcoes_2026

Funções do envio **SIGFIS (TCE-RJ)** de 2026: mapas de entidades com `unidade_tce`, códigos de alteração orçamentária, equivalências bancárias e de consignações, conta contábil TCE por campo adicional, tipo de conta bancária e conta pagadora.
Há uma versão por ano (2021–2026 nos exemplos). Comentários dizem que algumas funções existem iguais no componente `sigein_util_contabil` da Custom.

**Funções exportadas** (`Scripts.exportar`, linha 445)

| Função | Linha | Parâmetros | Devolve |
|---|---|---|---|
| `getEntidadesById` | 1 | nenhum | mapa `[id: x] -> [id, cnpj, nome, unidade_tce]` |
| `getEntidadesByCnpj` | 26 | nenhum | mapa `[cnpj: x] -> [...]` |
| `getTipoAlteracao` | 51 | `via, enquadramento, tipoMovimentacao` (textos) | mapa `[tipoAlteracao, fonteAbertura, codigoCreditoAdicional]` (códigos do TCE em texto) |
| `getEquivalenciaBanco` | 84 | `exercicio, entidade` | mapa `[banco, agencia, conta, tipoDeAplicacao, tipo 'C'/'A'] -> [mascara]` |
| `getCpfOrdenadorByOrganograma` | 144 | `organograma` (número), `data` | CPF do ordenador vigente na data (texto; `''` se não achar) |
| `getEquivalenciaConsignacoes` | 171 | `exercicio, entidade` | mapa `[retencao: descrição] -> [mascara]` |
| `getConfiguracaoPlanoContasId` | 190 | `exercicio, entidade` | id do plano ou `""` |
| `getMapaContaContabilCampoAdicionalTCEByContaId` | 200 | `exercicio, entidade` | mapa `[id] -> [conta: 9 primeiros caracteres de contaContabil_tce]` |
| `getMapaContaContabilCampoAdicionalTCEByMascara` | 221 | `exercicio, entidade` | mapa `[mascara sem pontos, completada com zeros até 19] -> [conta]` |
| `getEncerramentoPeriodo` | 246 | `exercicio, entidade, mes` | registro de `encerramentoPeriodo` com status `PERIODO_ENCERRADO` até o fim do mês, ou `false` |
| `getString` | 257 | `str` | `<![CDATA[...]]>` com `\n` e `\u001A` trocados por espaço |
| `getClassificacaoContaContabil` | 263 | `numContaContabil` | sempre `""` (função vazia) |
| `getTipoContaBancaria` | 273 | `mascara, classificacao` | número 1–10 (tabela SIGFIS); `FOPAG` → 2; padrão 1 |
| `getContaContabil` | 304 | `entidade, exercicio, tipoConta, contaBancariaEntidadeId, tipoAplicacaoId, retencaoDescricao` | mapa `[contaContabil, classificacaoContaBancaria]` |
| `getContaBancaria_peloRecurso_ou_contaPadrao` | 366 | `entidade, exercicio, recursoId, valor` | mapa `[contaPagadora: [ValorContaPagadora, Banco, Agencia, ContaBancaria, TipoContaBancaria], contaBancariaEntidade_id]` |
| `getDatabaseIdByEntidade` | 438 | `entidade` | `databaseId` da entidade |

**Fontes `Dados.*`**
- `contabilidade.v1.entidades` — sem critério (todas), campos `camposAdicionais.padrao.unidade_tce, id, nome, cnpj` (6, 31); `databaseId` (440).
- `contabilidade.v1.itensEquivalenciasInformados` — `configuracaoEquivalencia.descricao` = "Contas bancárias (correntes)" / "(aplicação)" (91–92), ou in ('Consignações','Pagamentos antecipados') com `item.descricao = 'Retenção'` (176).
- `contabilidade.v1.ordenadoresDespesas.organogramas.periodos` — `organogramaOrdenador.organograma.numero`; se vazio, tenta prefixo de 2 dígitos + `000` (145–157).
- `contabilidade.v1.parametroEscrituracao` (191), `contaContabil` com `camposAdicionais(padrao(contaContabil_tce))` (202–205, 223–226), `encerramentoPeriodo` (250–252).
- Bancos: `contasBancariasEntidades`, `contasBancariasEntidadeExercicio`, `vinculoContaContabil` (tipo `CONTA_BANCARIA` ou `TIPO_APLICACAO`), `contasBancarias.vigenciasTipoAplicacao`, `contaBancariaEntidadeTipoAplicacao`, `contaBancariaAdministracaoRecurso`, `contaBancariaRecursoMovimentado` (309–312, 319, 367–369).

**Grava ou envia?** Não. so_leitura confirmado; só `busca`.

**Como os exemplos usam** (6 importam a versão 2026, como `funcoesSIGFIS`)
- `tce-rj-sigfis-informes-mensais-2026/script.groovy`: importa (3); `getEntidadesById()[[id: entidadeId]]` (14).
- `vdc-rj12-contas-contabeis-vinculadas-a-contas-bancarias/script.groovy`: importa (42).
- Chamadas nos 6: `getEntidadesById` 4, `getEquivalenciaConsignacoes` 1, `getCpfOrdenadorByOrganograma` 1.

**Armadilhas**
- Chaves dos mapas são **mapas** (`[id: x]`, `[cnpj: x]`), não o valor puro: use `mapa[[id: 10]]`.
- `getContaContabil` refaz `getEquivalenciaBanco` e `getEquivalenciaConsignacoes` **a cada chamada** (305–306): num laço por conta, fica lento. Melhor chamar uma vez fora.
- Ordem de prioridade real da conta contábil: vínculo do cadastro (`vinculoContaContabil`) e, se não houver, equivalência. O comentário (299–302) fala em campo adicional primeiro, mas a busca por campo adicional está comentada (307).
- `getConfiguracaoPlanoContasId` devolve `""` sem plano; os `getMapaContaContabil*` montam `configuracao.id = ` vazio (provável erro).
- Linhas 207/228: `x?:"" != ""` funciona por acaso (o `?:` tem precedência menor); na prática testa se o campo adicional tem valor.
- `getTipoContaBancaria`: máscaras repetidas entre casos (ex.: `121310101` está no caso 3 e no 10); vale o primeiro. Devolve número, mas começa como `""`. Casos 7–9 estão comentados.
- `getCpfOrdenadorByOrganograma` devolve **CPF** (dado pessoal): não registrar em conferência.
- `getEncerramentoPeriodo` usa a data sem aspas no critério (`data >= 2026-01-31`, linha 251) (provável que a API aceite; confirmar se mexer).
- Funções com `se`/`retornar`/`percorrer` (sintaxe em português) e outras com `if`/`return`: as duas funcionam.
- Sem segredos.

---

### Resumo: encerramento, VDC e notificação

- Para **VDC**: `vdc.script` (resolver/anexar) + `vdc.fonte.dados` (fonte + `pathParams*_GET`) + `vdc.criterios` + `vdc.numeros`. Todos só leitura.
- Para **fases de encerramento/início**: `encerramento.inicio` (lê configurações) + `gerar.arquivo` (CSV) + `Metadados.json`. O script não grava; gera arquivos para o processo do Contábil.
- **`notifica.execucao` envia** para Google Chat quando `isMsgApp: true`; o `classificar.py` passou a pegar o `setMsgError` em 2026-11-30.
- `util.log` chama serviço externo (UUID) e gera HTML que conversa com uma API Heroku quando aberto.

### componente_rreo_anexo3_2026

**Para que serve.** Apura o RREO Anexo 3, o Demonstrativo da Receita Corrente Líquida (RCL). Monta os 12 meses móveis (meses do exercício anterior mais os meses do exercício corrente até `mes`). Calcula cada linha da RCL, as deduções, a RCL ajustada para endividamento e a RCL ajustada para despesa com pessoal. Também calcula a previsão atualizada. O RGF Anexo 1 (abaixo) e o RREO Anexo 14 usam este componente para obter a RCL.

#### Funções exportadas

- `listaQuadroRelCompleto(params)` (exportada na l. 1359; o corpo é a closure `anexo3RCL`, l. 62).
- Parâmetros (mapa):
  - `exercicio` (int);
  - `mes` (1 a 12; acima de 12 vira 12);
  - `consolidado`: `"N"` (individual, filtra `entidade.id in listaEntidade`), `"S"` (todas as entidades da base) ou `"S-STN"` (todas as entidades e busca o exercício anterior na API da STN);
  - `listaEntidade` (lista de ids);
  - `assinatura` (código para `utilitarios.geraAssinatura`);
  - `modelo` (opcional, padrão `"F"`; `"E"` = regras do PR);
  - `listaEntidadeIndireta` (opcional, só usada com `modelo: "E"`).
- Os exemplos passam também `buscaSTN` e `mostraLog`. O componente não lê esses dois.
- Retorno: uma lista com **um** mapa:
  - `mesano1`..`mesano12`: rótulos "Mês/Ano" das 12 colunas.
  - `listaQuadroAnterior`: 12 mapas, um por mês, com `anoAnterior`, `mesAnterior` e `valor*` por linha. Exemplos: `valorReceitasCorrentes`, `valorIPTU`, `valorISS`, `valorITBI`, `valorIRRF`, `valorCotaParteFPM`, `valorTransFUNDEB`, `valorDeducoes`, `valorDeducaoFundeb`, `valorContribServidor`, `valorCompensFinancRegPrev`, `valorRendimentosPrevidenciarios`, `valorReceitaCorrenteLiquida`, `valorTransfObrigatoriaIndividuais`, `valorTransfObrigatoriaBancada`, `valorRecursosAgentesComunitarios`, `valorReceitaCorrenteLiquidaAjustada_1` e `_2`.
  - `*_soma`: total de 12 meses por linha. Exemplos: `Receita_Corrente_Liquida_soma`, `ReceitaCorrenteLiquidaAjustada_1_soma`, `ReceitaCorrenteLiquidaAjustada_2_soma`, `TransfObrigatoriaIndividuais_soma`.
  - `valor*_prev`: previsão atualizada.
  - `listaAssinaturas`.

#### Como apura

**1. Exercício anterior (meses `mes+1` a 12 do ano anterior).** Há três caminhos. A ordem é esta:
- **API da STN** (l. 269-307). Só entra com `consolidado = "S-STN"` e `mes < 12` (`isSTN = null`, l. 66). Importa `componente_rreo_anexo3_stn_2026` e chama `STNAnexo3(exercicio: anterior, mes:…, map: mapaRCL)`. Esse componente preenche o mapa direto.
- **CSV de saldos anteriores** (l. 311-650). Usa a fonte `Dados.contabilidade.v1.fonteLrfRreoAnexoRclAnterioresAtualizada` (campos `entidade, exercicio, mes, linha, chave, valor`). Só entra se há valor diferente de zero em alguma entidade. Cada `chave` vira uma linha:
  - receitas: `REC_TRIBUTARIA_IPTU/ISS/ITBI/IRRF/OUTROS`, `REC_CONTRIBUICOES`, `REC_PATRIMONIAL_RENDIMENTOS_APLICACAO`, `REC_PATRIMONIAL_OUTRAS`, `REC_AGROPECUARIA`, `REC_INDUSTRIAL`, `REC_SERVICOS`;
  - transferências: `REC_TRANSFERENCIAS_FPM/ICMS/IPVA/ITR/LC_61_1989/LC_87_1996/FUNDEB/OUTRAS`, `REC_OUTRAS_REC_CORRENTES`;
  - deduções: `DED_REC_COMPENS_REGIMES_PREVIDENCIA`, `DED_REC_CONTRIB_SERVIDOR`, `DED_REC_RENDIMENTO_APLICACOES_PREVIDENCIARIOS`, `DED_REC_FUNDEB`;
  - ajustes: `REC_TRANSF_EMENDAS_INDIVIDUAIS`, `REC_TRANSF_EMENDAS_BANCADA`, `REC_TRANSF_AGENTES_COMUNITARIOS`.
- **Movimentação do sistema.** Se não houve STN nem CSV, e `mes < 12`, o critério da movimentação inclui `exercicio.ano = anterior and mes in (meses anteriores)` (l. 655-659).

**2. Exercício corrente.** Usa `Dados.contabilidade.v1.movimentacaoBalanceteMensalReceita` (l. 665).
- Campos: `exercicio.ano, mes, valorPrevisto, valorAlteracao, valorRealizado, deducaoExercicio.deducaoReceita(tipo,id), receita.natureza(marcadores,numero), recurso(id,numero), entidade.id`.
- Valor da coluna: `valorRealizado`.
- Previsão atualizada: `valorPrevisto + valorAlteracao`, só para linhas do exercício corrente (CON-120936, l. 696).

**3. Mapa de linhas por prefixo da natureza de receita.** `subTexto` de 1, 2, 3, 4, 6 e 7 dígitos (l. 679-684):

| Linha | Regra |
|---|---|
| Impostos, taxas e contribuições de melhoria | 2D `11` |
| IPTU | 6D `111250` |
| ISS | 7D `1114511`, `1114512` |
| ITBI | 6D `111253` |
| IRRF | 6D `111303` |
| Outros impostos | diferença: 11 − (IPTU + ISS + ITBI + IRRF) |
| Contribuições | 2D `12` |
| Patrimonial | 2D `13` |
| Rendimentos de aplicação | 6D `132101`..`132105`, `132999` (outras patrimoniais = 13 − rendimentos) |
| Agropecuária / Industrial / Serviços | 2D `14` / `15` / `16` |
| Transferências correntes | 2D `17` |
| Cota-parte FPM | 7D `1711511`, `1711512` |
| Cota-parte ICMS | 6D `172150` |
| Cota-parte IPVA | 6D `172151` |
| Cota-parte ITR | 6D `171152` |
| LC 61/1989 | 6D `172152` |
| LC 87/1996 | 6D `171951`, só no modelo PR |
| FUNDEB (transferência) | 4D `1715` ou 6D `175150` |
| Outras transferências | diferença: 17 − (todas as anteriores, incluindo FUNDEB) |
| Outras receitas correntes | 2D `19` |

**4. Deduções da RCL.**

| Linha | Regra (modelo federal) |
|---|---|
| Contribuição do servidor ao plano de previdência | 6D `121501`, `121502`, `121503`, `121550`, `121551`. Com a variável `E` entra também `199901` (aporte para déficit atuarial do RPPS, CON-143640, regra do TCE-SC) |
| Compensação financeira entre regimes | 6D `199903` (no PR também `199901`) |
| Rendimentos de recursos previdenciários | 6D `132104` (no PR: 3D `132` com origem de recurso `08`) |
| Dedução para formação do FUNDEB | linhas com `deducaoReceita.tipo == "FUNDEB"` e natureza começando por `1`, valor × −1 (l. 878-882) |
| Outras deduções | sempre 0 |

As receitas das linhas 2 a 3 só somam quando a linha **não** é dedução FUNDEB (`if(!isDeducaoFundeb)`, l. 699).

**5. Ajustes da RCL (emendas e ACS/ACE).** Usam `utilitarios.configRecursosSTN(exercicio)` mais a do ano anterior. A configuração dá `fonteDestinacao` e `codExecucao` de cada recurso.

| Linha | Regra (modelo federal) |
|---|---|
| Emendas individuais | 3D `171` e CO `3110`/`3111` (no exercício anterior, só `3110`) |
| Emendas de bancada | 3D `171`, CO `3120`/`3121`, exceto fonte `x604` |
| ACS/ACE | 3D `171`, fonte `x604` e CO ≠ `3120` |

- Sem configuração STN, o componente cai para os **marcadores da natureza de receita**: "Emenda Parlamentar Individual", "Emenda Parlamentar de Bancada", "Remuneração: ACS e ACE".
- `Ajustada_1` = RCL − individuais (limite de endividamento).
- `Ajustada_2` = RCL − (individuais + bancada + ACS) (limite de despesa com pessoal).

**6. Entidades e consolidação.**
- `"N"`: filtra pelas entidades da lista.
- `"S"` e `"S-STN"`: não filtra. Somam todas as entidades da base.
- No CSV, o componente procura a primeira entidade que tem dados e usa a fonte dela. No `"N"`, filtra pela coluna `entidade` do CSV.
- Não há corte por poder: a RCL é do ente.

**7. Modelo PR (`modelo: "E"`) com administração indireta** (CON-138079, l. 1021-1210). Para cada entidade de `listaEntidadeIndireta`, lê `Dados.contabilidade.v1.balanceteDinamico` (contas `41*`, `42*`, `43*`, `44*`, `49*` do plano da entidade). Soma o movimento do mês nas linhas por máscara: `41` (nível 2), `42`, `44`, `431/432`, `433`, `4991/4992`, `4995`.

#### O que muda por ano

- O nome do componente traz o ano (`_2026`) e importa `componente_rreo_anexo3_stn_2026`.
- Os comentários citam chamados CON (120936, 126390, 138079, 141847, 143640). Não há referência explícita à portaria nem à edição do MDF.
- Provável: as listas de naturezas e de CO (3110/3111, 3120/3121) seguem o ementário do ano e mudam a cada versão.

#### Grava ou envia?

`classificar.py`: **so_leitura**. Na leitura, só há `busca` em fontes `Dados.*` e montagem de mapas. Não há gravação, `Http` nem e-mail.

#### Como os exemplos usam

Todos chamam `listaQuadroRelCompleto`:
- `rreo-anexo-03-demonstrativo-da-receita-corrente-liquida-relatorio-2/fonte.groovy:37-46` passa `exercicio, consolidado, listaEntidade, mes, assinatura, buscaSTN, modelo: "F"`. As outras variantes `-relatorio`, `-3`..`-8` fazem o mesmo; as antigas usam chamada posicional.
- `xlsx-anexo-03-demonstrativo-da-receita-corrente-liquida/fonte.groovy:37-38`.
- `rreo-anexo-14-demonstrativo-simplificado-do-relatorio-resumido-da-execucao-orcamentaria-relatorio-8/fonte.groovy:4,258-264` lê só `Receita_Corrente_Liquida_soma`, `ReceitaCorrenteLiquidaAjustada_1_soma` e `_2_soma`.
- Dentro de `componente_rgf_anexo1_2026` (l. 1751).

#### Armadilhas

- **`"S"` não é "as entidades da lista"**: é a base inteira. Para RCL de um conjunto de entidades, use `"N"`.
- **STN só em `"S-STN"` com mês < 12.** Em dezembro, todos os 12 meses são do exercício corrente.
- **Prioridade dos dados do ano anterior: STN, depois CSV, depois movimentação.** Um CSV carregado (mesmo de outra entidade) prevalece sobre a movimentação. Para conferir valores, primeiro veja se há linhas em `fonteLrfRreoAnexoRclAnterioresAtualizada` do ano anterior.
- **Condição estranha nas transferências.** No modelo federal, as transferências correntes (FPM, ICMS etc.) e a transferência do FUNDEB só somam quando `deducaoExercicio.deducaoReceita.id != nulo` (l. 783, 845). Provável que esse campo não venha nulo em linhas comuns; conferir antes de reproduzir a regra.
- **Os ajustes dependem da configuração STN dos recursos.** Sem ela, dependem dos marcadores da natureza de receita. Recurso sem configuração e sem marcador não é deduzido.
- **A chamada ao STN usa `mes: min−1`**, exceto quando o primeiro mês é 1 (l. 273). Provável ajuste para a API da STN.
- **`valor*_prev` (previsão)** considera só o exercício corrente.
- **Com variável `E` vale o mapeamento do e-Sfinge (TCE-SC).** A variável é `Variavel.BTH_GERAR_SICONFI_ESTADUAL_FEDERAL = "E"` (diferente de `modelo: "E"`, que é o PR). Ela muda as emendas (natureza 1 e CO 3110/3210/3120), o ACS (natureza 1 e FR 604) e a contribuição do servidor (+199901).

---

### componente_rgf_anexo1_2026

**Para que serve.** Apura o RGF Anexo 1, o Demonstrativo da Despesa com Pessoal. Monta os 12 meses (ou o período `mesInicio..mes`) com:
- despesa bruta (ativo, inativo, terceirização, não executada orçamentariamente);
- despesas não computadas (§1º art. 19 da LRF);
- despesa líquida e a coluna de inscritas em RPNP;
- quadro de consórcios;
- RCL e RCL ajustada (via `componente_rreo_anexo3_2026`);
- limites máximo, prudencial e de alerta;
- percentual da DTP sobre a RCL ajustada.

#### Funções exportadas

- `listaDadosRelatorio(params)` (exportada na l. 2144; corpo `anexoRGF1`, l. 131).
- Parâmetros:
  - `exercicio`, `mes`;
  - `emissao`: `"ATE"` (12 meses até o mês) ou `"NO"` (período `mesInicio..mes`);
  - `mesInicio` (só com `"NO"`);
  - `poder`: `CONSOLIDADO`, `EXECUTIVO`, `LEGISLATIVO`, `INDIVIDUAL` ou as versões com STN `C-STN`, `E-STN`, `L-STN`;
  - `listaEntidade`;
  - `valorRCLManual`, `valorEmendasIndividuais`, `valorEmendasBancada` (substituem o calculado quando não nulos);
  - `transfConsorcio`: `"SIM"` conta as modalidades 71/73/74 como despesa da entidade; `"NAO"` exclui essas modalidades e usa a prestação de contas do consórcio;
  - `assinatura`.
- Os exemplos passam também `uf` e `mostraLog`. O componente não lê esses dois.
- Retorno: lista com um mapa:
  - `mesano1..12`;
  - `listaRelatorio`: um item por mês, com `despesaBrutaPessoal`, `pessoalAtivo*`, `pessoalInativo*`, `outrasDespesasPessoalTerceirizacao`, `despesaPessoalNaoExecutadaOrcamentariamente`, `despesaNaoComputadas`, `indenizacoesDemissaoVoluntaria`, `decorrentesDecisaoJudicial`, `despesasExerciciosAnteriores`, `inativosPensionistasRecursoVinculado`, `despesasVantagensAgentes` (ACS/ACE), `despesasPisoEnfermagem`, `despesaLiquidaComPessoal`, `valorReceitaCorrenteLiquida`, `valorRCLTotalAjustada`;
  - totais `total*`, colunas RPNP `total*RNP`, somas `soma*` (liquidado + RPNP);
  - `totalRCL`, `totalRCLAjustada`, `totalLimiteMaximo/Prudencial/Alerta`, `percentual*Impresso`, `totalDespesaTotalPessoal`;
  - `percentualDespesaTotalPessoal` (texto com "%") e `percentualDespesaTotalPessoalSiconfi` (número);
  - `totalTransfObrigatoriaIndividuais/Bancada`, `totalRecursosAgentesComunitarios`;
  - `listaConsorcios` (um mapa por credor do consórcio), `listaAssinaturas`.

#### Como apura

**1. Exercício anterior.**
- Com `poder` `*-STN` e sem `mesInicio`: `componente_rgf_anexo1_stn_2026.STNAnexo1(...)` (l. 336-339).
- Senão, CSV `Dados.contabilidade.v1.fonteLrfRgfAnexoPessoalAnteriores` (l. 346-458), com chaves:
  - ativo e inativo: `DESP_PESSOAL_ATIVO_VENCIMENTOS`, `_ATIVO_OBRIG_PATRONAIS`, `_INATIVO_APOSENTADORIAS`, `_INATIVO_PENSOES`;
  - terceirização: `_CONTRATOS_TERCEIRIZACAO`, `_CONTRATOS_TERCEIRIZACAO_EXC34`;
  - não computadas: `_NAO_COMPUT_DEMISSAO`, `_DECISAO_JUDICIAL`, `_EXERC_ANTERIORES`, `_INATIV_REC_VINCULADOS`, `_INATIV_AGENTES_COMUNITARIOS`, `_INATIV_AGENTES_ENFERMAGEM`.
  - Linha com `mes` vazio no CSV **suspende** a execução (l. 375).
- Sem STN e sem CSV: o exercício anterior entra em `listExercicio` e é apurado pelos empenhos, como o corrente (l. 463-469).

**2. Despesa liquidada do período.**
- Fonte: `Dados.contabilidade.v1.balanceteMensalEmpenhos` (l. 473).
- Critério: `empenho.natureza.numero like '31%' or '33%'`, `resto = false`. Uma busca por entidade × exercício × mês.
- Valor: `valorLiquidado`.
- RPNP do período (só quando `mes == 12`, `isRestoNPCMes12`, l. 181 e 563): `valorEmpenhado − valorLiquidado`.
- Recurso usado: `recursoVinculoDetalhamento`, senão `recursoVinculo`, senão `recursoValidoExercicio`.

**3. Mapa de linhas por natureza da despesa.** Regex e prefixos; o elemento é `subTexto(4,2)`.

| Linha | Regra |
|---|---|
| Vencimentos e vantagens | `31..(04\|08\|11\|12\|16\|17\|41\|46\|49\|67\|96)` (exceto `31900415`). Também 4D `3120, 3122, 3131…3199`, 6D `319691`, `339004` e uma lista de 8 dígitos (`31909101`…`31919498`). Pelo "cálculo 2": `31..99`, `319591/2/4`, `319692/4` e outra lista de 8D, com CO de RPPS excluído |
| Obrigações patronais | `31..(07\|13)` mais `31909207`, `31909213`, `31900415`, `319191xx`/`319192xx` |
| Aposentadorias | 6D `319001`, `319086`, `319186` mais lista 8D. Pelo cálculo 2, os mesmos códigos `99` quando o CO é de RPPS (1111/2111 ou 1121/2121) |
| Pensões | 6D `319003` mais lista 8D |
| Terceirização (§1º art. 18) | `33..34` mais `33909134`, `33909234` |
| Não executada orçamentariamente | registro contábil, conta `86331` (crédito) |
| Terceirização por registro contábil | conta `86332` (crédito − débito). Ambas vêm de `Dados.contabilidade.v1.registroContabil` (l. 914), com `identificacao.tipo = 'D'` |

**4. Despesas não computadas.** A fonte vem da configuração STN; sem ela, dos marcadores do recurso.

| Linha | Regra |
|---|---|
| Indenizações por demissão | elemento `94`, fora das fontes de RPPS/ACS/piso (`listaFontes` 800/801/803/804, mais 604/605 quando não é RPPS) |
| Decisão judicial de período anterior | elemento `91` mais `33909134` |
| DEA de período anterior | elemento `92` mais `33909234`, **só em dezembro** (`isRestoNPCMes12`) |
| ACS/ACE | grupo 31 (mais 33..34) com fonte `604` ou marcador "Remuneração: ACS e ACE" |
| Piso da enfermagem | grupo 31 (mais 33..34) com fonte `605` ou marcador "Remuneração: Profissionais Enfermagem", × **0,72** (exercício corrente) ou **0,81** (exercício anterior) (l. 724) |
| Inativos e pensionistas com recursos vinculados | elementos `01, 03, 86, 91, 92, 94` com fonte 800/801/802/803 (sem 802 para 86/91/92/94, sem 804 conforme o poder) ou marcadores de RPPS |

**5. Poder (Executivo/Legislativo).**
- Legislativo = entidade com natureza jurídica `1066` (`Dados.suite.licenciamento.v1.entidades`).
- RPPS = `entidade.rpps`.
- Para RPPS, o poder sai do CO do recurso: `1111/2111` = RPPS do Executivo; `1121/2121` = RPPS do Legislativo.
- `condicaoRPPS` (com configuração STN), `condicaoRPPSAux` (sem configuração) e `condicaoRPPS2Ativo/Inativo` decidem, linha a linha, se o empenho entra no poder emitido.
- `INDIVIDUAL` verifica se a lista é uma entidade RPPS ou Legislativo (CON-133046).

**6. Restos a pagar quando `emissao = "ATE"` e `mes ≠ 12`** (l. 959-1250).
- Lê `Dados.contabilidade.v1.balanceteRestosMensal` do exercício corrente.
- Considera `exercicioOrigem` a partir do exercício anterior.
- Soma às colunas RPNP: (inscritos RPNP + em liquidação) − (cancelados RPNP + em liquidação), com as mesmas regras de natureza.

**7. Consórcios.**
- Com `transfConsorcio = "SIM"`, as modalidades 71/73/74 entram nas linhas. O quadro de consórcios recebe o **pago** de `3171*` (l. 816-898).
- Com `"NAO"`, lê `Dados.contabilidade.v1.despesaConsorcioPrestacaoContas` (acumulado do mês menos acumulado do mês anterior) e distribui nas mesmas linhas (l. 1252-1672).

**8. RCL.**
- Importa `componente_rreo_anexo3_2026` (l. 1751) com:
  - `consolidado`: `"S-STN"` para `*-STN`, `"N"` para `INDIVIDUAL` e `"S"` para o resto. Executivo e Legislativo usam a RCL do ente inteiro.
- `emissao "NO"`: soma só os meses do período em `listaQuadroAnterior`.
- `emissao "ATE"`: usa `Receita_Corrente_Liquida_soma`.
- RCL ajustada = RCL − (individuais + bancada + ACS).

**9. Limites** (l. 1776-1803):

| Poder | Máximo | Prudencial | Alerta |
|---|---|---|---|
| CONSOLIDADO | 60% | 57% | 54% |
| LEGISLATIVO | 6% | 5,7% | 5,4% |
| EXECUTIVO / INDIVIDUAL | 54% | 51,3% | 48,6% |

- Prudencial = máximo × 0,95. Alerta = máximo × 0,90.
- DTP = despesa líquida + RPNP líquido.
- Percentual = DTP / RCL ajustada × 100.

**10. DEA (CON-122177/131213/143899, l. 1806-1850).**
- Em dezembro, a DEA de cada mês é movida para o mês 12 do respectivo ano.
- Nos outros meses, a DEA dos meses do ano corrente é zerada. Com TCE-SC, ela não é zerada.

#### O que muda por ano

- Percentuais do piso da enfermagem fixos no código: 0,72 / 0,81 (2026 / 2025).
- Tabela do TCE-SC por ano (l. 1916): 2023 = 1,0 … 2026 = 0,72 … 2033 = 0,09.
- Comentário "@CON-133046: Removida regra do naoEncaixeLinha para 2026". Antes, todo grupo 31 não classificado ia para Vencimentos. Hoje só vai com a variável `E` (TCE-SC).
- Nomes `_2026` nos `importar` (`componente_rreo_anexo3_2026`, `componente_rgf_anexo1_stn_2026`).
- Sem citação explícita da edição do MDF.

#### Grava ou envia?

`classificar.py`: **so_leitura**. Confirmado na leitura: só `busca` e `suspender` (erro de CSV). Não há gravação nem envio.

#### Como os exemplos usam

Todos chamam `listaDadosRelatorio`:
- `rgf-anexo-01-demonstrativo-da-despesa-com-pessoal-relatorio-5/fonte.groovy:125-139`. Escolhe `componente_rgf_anexo1_consorcio_2026` quando `poder == "CONSORCIO"`. Valida `emissao`/`mesInicio` antes.
- `xlsx-anexo-01-demonstrativo-da-despesa-com-pessoal/fonte.groovy:125-128`.
- `rgf-anexo-06-demonstrativo-simplificado-do-relatorio-de-gestao-fiscal-relatorio-7/fonte.groovy:159-171`, com `emissao: "ATE"` e `assinatura: "0"`.
- `custom-envio-de-alerta-de-limite-da-rcl/script.groovy:30` usa `poder: "E-STN"`, `emissao: "ATE"` e o mês corrente. É script de alerta da Custom.
- As variantes antigas (`rgf-anexo-01-…-relatorio`, `-2`, `-3`, `-estados-df-e-municipios*`) chamam de forma posicional `(exercicio, mes, poder, listaEntidade, valorRCLManual, transfConsorcio, assinatura)`. Provável que tenham sido feitas para versões anteriores do componente.

#### Armadilhas

- **Sem RPNP de dezembro, a coluna RPNP muda de natureza.** Em dezembro, RPNP = empenhado − liquidado do ano. Em outros meses com `"ATE"`, vem do `balanceteRestosMensal` (inscrito − cancelado). Com `"NO"` e mês ≠ 12, a coluna fica zerada.
- **DEA (elemento 92) só é deduzida em dezembro** (fora do TCE-SC). Nos outros meses ela fica na despesa bruta, se a natureza bater.
- **A RCL do Executivo e do Legislativo é a consolidada (`"S"` = base inteira).** Se a base tiver entidades de outro ente, a RCL fica errada.
- **`listaRelatorio` cruza mês da despesa com mês da RCL por posição (`iRCL`)**, não por chave (l. 1941-1948). Funciona se as duas listas vierem na mesma ordem.
- **A configuração de recursos STN muda tudo.** Com `configRecursosSTN`, valem fonte e CO. Sem ela, valem os marcadores. O regex de `isAtivoVencimentosVantagens` e de `isInativoAposentadoriasReserva` (l. 55-61) tem parênteses sem escape: `Pessoal (Ativo)` vira grupo de regex. Provável que não encontre marcadores escritos com parênteses.
- **Quadro de consórcios (modo "SIM")** usa `bEmpenhos.empenho.credor.nome` (l. 820), mas `credor` não está nos `campos` da busca (l. 474-475). Provável que todos os consórcios caiam numa chave com nome nulo.
- **Bloco de prestação de contas de consórcio (modo "NAO"):**
  - ACS e piso usam `valorRNP`, que sobra do laço anterior (l. 1574, 1587).
  - `wDespesaNaoComputadas` não soma ACS nem piso (l. 1634).
  - `pensionistas` recebe `inativosPensionistasRecursoVinculado` (l. 1654).
  - `ultimoDiaMes` é chamado com `(ano, mes)` (l. 1273, 1295), mas no resto do código é `(mes, ano)` (l. 916).
  - Provável que sejam bugs. Confira antes de comparar valores desse modo.
- **Os valores manuais substituem o que o componente calcula.** `valorRCLManual`, `valorEmendasIndividuais` e `valorEmendasBancada` trocam o valor calculado; ACS nunca é manual. As chaves `REC_TRANSF_*` do CSV só somam se `valorRCLManual` não for nulo, e depois são sobrescritas pelo componente da RCL.
- **Com a variável `BTH_GERAR_SICONFI_ESTADUAL_FEDERAL = "E"` vale o mapeamento do e-Sfinge (TCE-SC):**
  - força `transfConsorcio = "SIM"`;
  - exclui `0801/0805/0809/0856/1107` e `339004` da bruta;
  - joga o resto do grupo 31 em Vencimentos;
  - devolve estornos de liquidações anteriores ao período (`anulacoes.liquidacoesEmpenhos`, l. 1858);
  - limita ACS à receita FR 604 e o piso a XX% da receita FR 605 (lida de `movimentacaoBalanceteMensalReceita`).
  - Fora de SC essa variável não deve estar ligada.

### util_sigfis_arquivos_2026

#### Para que serve

- SIGFIS é o sistema do TCE-RJ que recebe as remessas da contabilidade municipal.
- Este componente **monta os arquivos XML** de cada remessa. Não busca dados sozinho (quase nunca): pede os dados prontos ao componente `util_sigfis_dados_2026` e só escreve o XML.
- Cada função gera **um** arquivo `Remessa<Nome>.xml` e devolve a lista de validações (erros e avisos).
- Grupos de arquivos (comentários do próprio código):
  - Orçamento (LOA): Orgao, UnidadeOrcamentaria, Programa, AcoesOrcamentarias, Dotacao, PrevisaoDeReceita.
  - Orçamento complementar: as mesmas, com sufixo `Comp`.
  - Receitas: AlteracaoOrcamentariaReceita, ReceitaArrecadada.
  - Despesas: AlteracaoOrcamentariaDespesa.
  - Empenho: Empenho, EmpenhoAtoJuridico, EmpenhoInstrumentoPrevio, AnulacaoDeEmpenho.
  - Liquidação: LiquidacaoDeEmpenho, ...FolhaPagamento, ...Adiantamento, ...Diaria, ...NotaFiscal, ...DocumentoDiverso, AnulacaoDeLiquidacaoDeEmpenho.
  - Pagamento: PagamentoDeEmpenho, AnulacaoPagamentoDeEmpenho, PagamentoDeEmpenhoConsignacaoRetencao, AnulacaoPagamentoDeEmpenhoConsignacaoRetencao.
  - Restos a pagar: Inscricao, Cancelamento, Liquidacao (+ Folha, Adiantamento, Diaria, NotaFiscal, DocumentoDiverso, Anulacao), Pagamento, PagamentoAnulacao, PagamentoConsignacaoRetencao, AnulacaoPagamentoConsignacaoRetencao.
  - Conta bancária e conciliação: ContaBancaria, ConciliacaoBancaria, ConciliacaoBancaria0 (mês 0), RegularizacaoConciliacaoBancaria.
  - Balancete.
  - PPA: PPAPrograma, PPAProgramaIndicador.

#### Dependências (linhas 9-10)

- `dadosSIGFIS = importar("util_sigfis_dados_2026")`: uma função `get<Remessa>` por arquivo, com o mesmo nome. Devolve um **mapa** (`dados.each{ k, v -> }`), não lista.
- `funcoesSIGFIS = importar("util_sigfis_funcoes_2026")`: aqui só é usada `getEncerramentoPeriodo` (linha 3441). `getString` aparece apenas em linhas comentadas.
  - `getEncerramentoPeriodo(exercicio, entidade, mes)` (no componente de funções, linha 246) busca em `Dados.contabilidade.v1.encerramentoPeriodo` com critério `entidade.id = ... and exercicio.ano = ... and data >= <último dia do mês> and status = 'PERIODO_ENCERRADO'`.

#### Funções exportadas (`Scripts.exportar`, linha 3920)

Todas devolvem `listaValidacoes`: lista de mapas `[tipoMsg: 'E'|'A', msg, sistema: entidade, link, solucao]`. Efeito colateral: `Resultado.arquivo(gerarArquivo)` quando não há erro.

| Função | Parâmetros | Arquivo | Linha |
|---|---|---|---|
| getRemessaOrgao | exercicio, entidade, codigoUnidadeGestora | RemessaOrgao.xml | 27 |
| getRemessaUnidadeOrcamentaria | (exercicio, entidade, ug) | RemessaUnidadeOrcamentaria.xml | 74 |
| getRemessaPrograma | (exercicio, entidade, ug) | RemessaPrograma.xml | 122 |
| getRemessaAcaoOrcamentaria | (exercicio, entidade, ug) | RemessaAcoesOrcamentarias.xml | 170 |
| getRemessaDotacao | (exercicio, entidade, ug) | RemessaDotacao.xml | 227 |
| getRemessaPrevisaoDeReceita | (exercicio, entidade, ug) | RemessaPrevisaoDeReceita.xml | 282 |
| getRemessaAlteracaoOrcamentariaReceita | exercicio, entidade, mes, ug | RemessaAlteracaoOrcamentariaReceita.xml | 332 |
| getRemessaReceitaArrecadada | (…, mes, ug) | RemessaReceitaArrecadada.xml | 385 |
| getRemessaAlteracaoOrcamentariaDespesa | (…, mes, ug) | RemessaAlteracaoOrcamentariaDespesa.xml | 437 |
| getRemessaEmpenho | (…, mes, ug) | RemessaEmpenho.xml | 542 |
| getRemessaEmpenhoAtoJuridico | (…, mes, ug) | RemessaEmpenhoAtoJuridico.xml | 650 |
| getRemessaEmpenhoInstrumentoPrevio | (…, mes, ug) | RemessaEmpenhoInstrumentoPrevio.xml | 713 |
| getRemessaAnulacaoDeEmpenho | (…, mes, ug) | RemessaAnulacaoDeEmpenho.xml | 776 |
| getRemessaLiquidacaoDeEmpenho | (…, mes, ug) | RemessaLiquidacaoDeEmpenho.xml | 861 |
| getRemessaLiquidacaoEmpenhoFolhaPagamento | (…, mes, ug) | …FolhaPagamento.xml | 982 |
| getRemessaLiquidacaoEmpenhoAdiantamento | (…, mes, ug) | …Adiantamento.xml | 1051 |
| getRemessaLiquidacaoEmpenhoDiaria | (…, mes, ug) | …Diaria.xml | 1125 |
| getRemessaLiquidacaoEmpenhoNotaFiscal | (…, mes, ug) | …NotaFiscal.xml | 1200 |
| getRemessaLiquidacaoEmpenhoDocumentoDiverso | (…, mes, ug) | …DocumentoDiverso.xml | 1282 |
| getRemessaAnulacaoDeLiquidacaoDeEmpenho | (…, mes, ug) | RemessaAnulacaoDeLiquidacaoDeEmpenho.xml | 1360 |
| getRemessaPagamentoDeEmpenho | (…, mes, ug) | RemessaPagamentoDeEmpenho.xml | 1470 |
| getRemessaPagamentoDeEmpenhoConsignacaoRetencao | (…, mes, ug) | …ConsignacaoRetencao.xml | 1574 |
| getRemessaAnulacaoPagamentoDeEmpenho | (…, mes, ug) | RemessaAnulacaoPagamentoDeEmpenho.xml | 1710 |
| getRemessaAnulacaoPagamentoDeEmpenhoConsignacaoRetencao | (…, mes, ug) | …xml | 1828 |
| getRemessaInscricaoRestosPagar | (…, mes, ug) | RemessaInscricaoRestosPagar.xml | 1946 |
| getRemessaRestosPagarCancelamento | (…, mes, ug) | RemessaRestosPagarCancelamento.xml | 2003 |
| getRemessaLiquidacaoRestosPagar | (…, mes, ug) | RemessaLiquidacaoRestosPagar.xml | 2092 |
| getRemessaLiquidacaoRestosPagarFolhaPagamento | (…, mes, ug) | …xml | 2214 |
| getRemessaLiquidacaoRestosPagarAdiantamento | (…, mes, ug) | …xml | 2283 |
| getRemessaLiquidacaoRestosPagarDiaria | (…, mes, ug) | …xml | 2359 |
| getRemessaLiquidacaoRestosPagarNotaFiscal | (…, mes, ug) | …xml | 2434 |
| getRemessaLiquidacaoRestosPagarDocumentoDiverso | (…, mes, ug) | …xml | 2516 |
| getRemessaLiquidacaoRestosPagarAnulacao | (…, mes, ug) | …xml | 2594 |
| getRemessaPagamentoRestosPagar | (…, mes, ug) | RemessaPagamentoRestosPagar.xml | 2703 |
| getRemessaPagamentoRestosPagarAnulacao | (…, mes, ug) | …xml | 2796 |
| getRemessaPagamentoRestosPagarConsignacaoRetencao | (…, mes, ug) | …xml | 2915 |
| getRemessaAnulacaoPagamentoRestosPagarConsignacaoRetencao | (…, mes, ug) | …xml | 3047 |
| getRemessaContaBancaria | (…, mes, ug) | RemessaContaBancaria.xml | 3165 |
| getRemessaConciliacaoBancaria | (…, mes, ug) | RemessaConciliacaoBancaria.xml | 3256 |
| getRemessaConciliacaoBancaria0 | (…, mes, ug) | RemessaConciliacaoBancaria.xml (mesmo nome) | 3316 |
| getRemessaRegularizacaoConciliacaoBancaria | (…, mes, ug) | …xml | 3375 |
| getRemessaBalancete | (…, mes, ug) | RemessaBalancete.xml | 3427 |
| getRemessaOrgaoComp | exercicio, entidade, mes, ug | RemessaOrgao.xml | 3517 |
| getRemessaUnidadeOrcamentariaComp | (…, mes, ug) | RemessaUnidadeOrcamentaria.xml | 3564 |
| getRemessaAcaoOrcamentariaComp | (…, mes, ug) | RemessaAcoesOrcamentarias.xml | 3612 |
| getRemessaProgramaComp | (…, mes, ug) | RemessaPrograma.xml | 3669 |
| getRemessaDotacaoComp | exercicio, entidade, ug (sem mês) | RemessaDotacao.xml | 3717 |
| getRemessaPrevisaoDeReceitaComp | exercicio, entidade, ug (sem mês) | RemessaPrevisaoDeReceita.xml | 3772 |
| getRemessaPPAPrograma | exercicio, entidade, ug | RemessaPPAPrograma.xml | 3823 |
| getRemessaPPAProgramaIndicador | exercicio, entidade, ug | RemessaPPAProgramaIndicador.xml | 3871 |

`ug` = `codigoUnidadeGestora` (campo adicional "Unidade TCE" da entidade). Função interna não exportada: `escreverElementoNulo(elemento, conteudo)` (linha 12).

#### Como monta cada arquivo (molde comum)

Todas as 50 funções seguem o mesmo molde:

1. `imprimir` separador e "Inicio da geração do arquivo".
2. `dados = dadosSIGFIS.get<Mesmo nome>(...)`.
3. `gerarArquivo = Arquivo.novo(nomeArquivo, 'xml', [indentar:'S'])`.
4. `escreverInicioElemento('Remessa<Nome>')`; em 23 arquivos também `escreverNamespace('http://www.w3.org/2001/XMLSchema-instance', 'xsi')`.
5. Se `dados != [:]`: abre a lista (ex.: `Empenhos`) e, para cada registro, abre o item (ex.: `Empenho`) com:
   - `Identificador` sequencial (contador local começando em 1);
   - um elemento por campo, sempre `"$v.Campo"` (texto). Os nomes dos elementos são os nomes dos campos do mapa vindo de `util_sigfis_dados_2026`.
   - sublistas aninhadas (SubElementos, Responsaveis, ConsignacoesRetencoes, LiquidacoesPagamento > ContasPagadoras, Atestadores) com o próprio `Identificador` sequencial.
6. Se `dados == [:]`: aviso `tipoMsg 'A'` "Não foram encontrados dados para o arquivo".
7. `escreverFimElementos()` fecha tudo.
8. Só chama `Resultado.arquivo(gerarArquivo)` se **não há erro 'E' e há dados**. Senão, imprime "Foram encontrados erros ... e ele não foi gerado!".

Detalhes de leiaute:
- Formato: XML indentado. Não há txt/csv, separador nem rodapé. Cabeçalho = elemento raiz `Remessa<Nome>`.
- Datas: o valor sentinela `"1800-01-01"` vira texto vazio (`v.X == "1800-01-01" ? "" : v.X`). Provável: o componente de dados usa 1800-01-01 para "sem data".
- Campos opcionais vazios: `escreverElementoNulo` escreve `<Campo xsi:nil="true"/>`. Lista vazia (ArrayList) também vira nil; lista cheia vira texto `join(",")`.
- Textos livres (Historico, Justificativa, Finalidade, Descricao, NumeroInstrumentoAlteracao, NumeroLeiAutorizativa): `escreverCData` dentro de `escreverInicioElemento/escreverFimElemento` (18 usos). Motivo no comentário do topo (11/05/2026): `escreverElementoTexto` trocava `<` `>` por entidades; com CDATA não troca.
- AcaoOrcamentaria: `PlanoOrcamentario` e `Beneficiarios` sempre nil (linhas 203-204 e 3645-3646). Campo `TipoAcao` recebe `v.TipodeAcao`.
- Balancete (3427): só busca dados se o período do mês estiver encerrado (`funcoesSIGFIS.getEncerramentoPeriodo`); senão erro 'E' "período ... ainda não foi encerrado". Pula linhas com `v.Valor == 0` (3458). Grava `Valor` em módulo: `Numeros.absoluto(Numeros.decimal(...))` (3477); o sinal fica em `NaturezaSaldo`.
- PPA (3823, 3871): **não** usa o contador; usa `v.Identificador` vindo dos dados.
- Consignação/retenção (1574, 1828, 2915, 3047): antes de buscar dados, lê `Dados.contabilidade.v1.entidades` com `camposAdicionais(padrao(dataEnvio_PagEmpConsigRet))`, critério `id = $entidade`, `primeiro:true`. Se o valor for `"retenção"`, chama a versão `_v2` da função de dados; senão, a versão normal.

Validações 'E' (bloqueiam o arquivo), por tema:
- Natureza de despesa sem equivalência TCE (`NaturezaDespesa == ""`): AlteracaoOrcamentariaDespesa, SubElementos de Empenho, Liquidação, Liquidação de RP, Anulação de liquidação de RP.
- Ato sem data de publicação (DataPublicacao / DataLeiAutorizativa = 1800-01-01): AlteracaoOrcamentariaDespesa.
- Sem ordenador de despesa no organograma (`CpfOrdenador == ""`): Empenho.
- Ato jurídico / instrumento prévio vazio ou código "99": EmpenhoAtoJuridico, EmpenhoInstrumentoPrevio.
- CPF de responsável vazio: anulações, pagamentos, liquidações (lista `ResponsaveisLiquidacao` vazia), cancelamento de RP.
- Folha sem ano/mês de referência; adiantamento sem CPF do servidor; diária sem data de retorno.
- Consignação: CPF vazio, com mensagem diferente por `origemDados` (`despesa_extra` x `retencao_liquidacao`/`retencao_pagamento` = campo adicional "CPF do responsável padrão" da entidade).
- Conta bancária: sem recurso padrão; sem equivalência contábil; conta contábil sem relacionamento TCE.
- Balancete: conta contábil sem relacionamento TCE; período não encerrado.

#### Grava ou envia?

- `classificar.py` = **so_leitura**.
- Na leitura: não há `Dados.*.criar/atualizar/excluir`, nem HTTP, nem e-mail. Só há `busca` (entidades) e chamadas a outros componentes. O efeito é gerar arquivos de resultado (`Resultado.arquivo`).
- Ressalva: os componentes importados (`util_sigfis_dados_2026`, `util_sigfis_funcoes_2026`) não foram classificados aqui; `getEncerramentoPeriodo` só faz `busca`.

#### Como os exemplos usam

Usam `util_sigfis_arquivos_2026` (em `exemplos/contabil`):
- `tce-rj-sigfis-informes-mensais-2026/script.groovy`, linhas 2-3 e 104-109: importa arquivos + funções. Pega a UG com `funcoesSIGFIS.getEntidadesById()[[id: entidadeId]].unidade_tce`. Tem listas `arqsMes0` (ContaBancaria, ConciliacaoBancaria0, InscricaoRestosPagar), `arqsMensais` (34 arquivos) e `arqsMes13` (InscricaoRestosPagar, Balancete). Chama dinamicamente `arquivosSIGFIS["get${arq}"](exercicio, entidadeId, mes, ug)` e junta os logs. Se houver validações, monta log HTML com `util.log`. Nome final: `SIGFIS_INFORMES_MENSAIS_<UG>_<AAAA><MM>.zip` via `Resultado.nome`.
- `tce-rj-sigfis-orcamento-2026/script.groovy`, linhas 34-59: chama as 6 funções do orçamento (sem mês).
- `tce-rj-sigfis-orcamento-complementar-2026/script.groovy`, linhas 35-60: chama Orgao/UnidadeOrcamentaria/AcaoOrcamentaria/Programa **Comp**, mas usa `getRemessaDotacao` e `getRemessaPrevisaoDeReceita` (versões **não** Comp).
- `tce-rj-sigfis-ppa-2026/script.groovy`, linhas 34-39: PPAPrograma e PPAProgramaIndicador.
- Existem conjuntos iguais para 2021 a 2025 (`util_sigfis_arquivos_<ano>` + `util_sigfis_funcoes_<ano>`), um por ano.
- Outros exemplos (`sigfis-relatorio-*`, `sigfis-confere-*`) importam direto `util_sigfis_dados_2026` para conferência; não usam este componente.

Ligação com `util_sigfis_funcoes_2026`: o script principal usa funções para achar a UG (`getEntidadesById`); este componente usa só `getEncerramentoPeriodo` (Balancete).

#### Armadilhas

- **Um componente por ano.** O nome tem `_2026` e importa `util_sigfis_dados_2026`/`util_sigfis_funcoes_2026`. Para outro exercício, usar o conjunto do ano certo.
- **Nada é gerado se houver um erro 'E'** naquele arquivo; os outros arquivos seguem. Sem dados também não gera (só aviso 'A').
- **Mesmo nome de arquivo em funções diferentes:** `getRemessaConciliacaoBancaria0` gera `RemessaConciliacaoBancaria.xml` (igual à mensal); as funções `Comp` geram os mesmos nomes das do orçamento. Provável: o mês define qual é chamada, então não colidem no mesmo zip.
- **Variáveis globais**: `gerarArquivo`, `dados`, `nomeArquivo`, `listaValidacoes`, contadores não têm `def`. `escreverElementoNulo` usa o `gerarArquivo` global. Funciona porque as funções rodam em sequência; chamar em paralelo ou aninhado quebraria (provável).
- **Chamada com 1 argumento** em fecho de 2 parâmetros: `escreverElementoNulo("ContasPagadoras")` (1541) e `escreverElementoNulo("LiquidacoesPagamento")` (1549), em PagamentoDeEmpenho. Provável erro de execução quando a lista estiver vazia.
- **ChaveDANFE nula** (1235, 2467): no ramo "senao" passa `"$v.ChaveDANFE"`; se o valor for `null`, vira o texto `"null"` e sai como conteúdo, não como nil (provável).
- **Nil com nome errado**: AnulacaoPagamentoDeEmpenhoConsignacaoRetencao escreve nil em `LiquidacoesDePagamento` (1920) em vez de `AnulacaoLiquidacoesDePagamentoDeEmpenho`; AnulacaoPagamentoRestosPagarConsignacaoRetencao escreve nil em `PagamentoRestosPagarConsignacaoRetencaoLiquidacaoPagamentoAnulacao` (3139) em vez de `LiquidacoesDePagamentosRPConsignacoesRetencoesAnulacoes`.
- **Elemento com acento**: `ValorRegularização` (3402), em RegularizacaoConciliacaoBancaria.
- **Sentinela de data não tratado** em PagamentoRestosPagarAnulacao: `DataAnulacao` vai cru (2834), sem trocar 1800-01-01 por vazio.
- **Mensagens com `$` faltando**: `/v.AnoLiquidacao` (1383) e `/v.AnoPagamentoRestosPagar` (2819) aparecem literais no log.
- **Configuração que muda o comportamento:**
  - campo adicional da entidade `dataEnvio_PagEmpConsigRet` = "retenção" troca a fonte das 4 remessas de consignação/retenção (`_v2`);
  - campo adicional "Unidade TCE" (`unidade_tce`) é obrigatório no script principal;
  - campo adicional "CPF do responsável padrão" da entidade (citado na mensagem de consignação);
  - equivalências TCE em naturezas de despesa e no plano de contas (campos adicionais).
- **Balancete depende do encerramento do período** no Contábil.
- Pistas de mudança por ano: comentário de 11/05/2026 (troca para CDATA); linhas comentadas com `gerarArquivo.escrever('<X xsi:nil=.../>')` mostram que antes o nil era escrito à mão e passou para `escreverElementoNulo`; versões `_v2` das consignações.
