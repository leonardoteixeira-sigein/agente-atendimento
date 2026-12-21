# Índice da base de conhecimento

Gerado por `python -m central.indice_conhecimento`; não edite à mão.
Arquivos grandes: abra só a seção, com Read offset=<linha> limit=<linhas da seção>, ou use Grep -n com o termo e leia em volta.


## ./

- `99-pendentes.md` — Conteúdos da central ainda não incorporados (próximas etapas) (1 KB, 5 linhas)

## artefatos/contabil/

- `artefatos/contabil/2026-12-03-bloqueios-e-desbloqueios.md` — Bloqueios e desbloqueios por recurso: campos, filtros e o que não filtra (2 KB, 22 linhas)
- `artefatos/contabil/componentes.md` — Componentes do Contábil (102 KB, 1156 linhas)
  - L15–43: Famílias
  - L44–69: Os 20 componentes estudados
    - L70–154: utilitarios_contabil_cloud
    - L155–183: custom_utilitarios_formatacoes_contabil
    - L184–211: util_filtro_nivel_conteudo
    - L212–232: util_service_layer
    - L233–276: sigein_util_contabil
    - L277–304: bth.contabil.auxiliar.envio.dados
    - L305–341: bth.contabil.utilitarios.auxiliar.cadastral
    - L342–398: bth.contabil.utilitarios.encerramento.inicio
    - L399–452: bth.contabil.encerramentoinicio.gerar.arquivo
    - L453–486: bth.contabil.utilitarios.escrever.json
    - L487–516: bth.contabil.utilitarios.notifica.execucao
    - L517–558: util.log
    - L559–590: vdc.script
    - L591–607: vdc.numeros
    - L608–630: vdc.fonte.dados
    - L631–652: vdc.criterios
    - L653–706: util_sigfis_funcoes_2026
    - L707–713: Resumo: encerramento, VDC e notificação
    - L714–840: componente_rreo_anexo3_2026
    - L841–997: componente_rgf_anexo1_2026
    - L998–1156: util_sigfis_arquivos_2026
- `artefatos/contabil/fontes.md` — Fontes de dados: Contábil (curado) (76 KB, 663 linhas)
  - L7–8: Demonstrativos da Lei 4.320, DCASP, balancetes, razão e diário
    - L9–25: Visão geral: que fonte usar em cada demonstrativo
    - L26–44: Parâmetros obrigatórios das fontes contábeis (o "parametros:" da busca)
    - L45–53: Dados.contabilidade.v1.parametroEscrituracao
    - L54–80: Dados.contabilidade.v1.balanceteDinamico
    - L81–105: Dados.contabilidade.v1.balanceteDinamicoContaCorrente (e `...Resumido`, `...ComSaldo`)
    - L106–115: Dados.contabilidade.v1.balanceteMensalContaCorrente
    - L116–133: Dados.contabilidade.v1.registroContabil
    - L134–139: Dados.contabilidade.v1.contaCorrenteRegistroContabil
    - L140–151: Dados.contabilidade.v1.contaContabil e contasContabeisExercicios
    - L152–157: Dados.contabilidade.v1.configuracaoContaCorrenteComponentes
    - L158–169: Dados.contabilidade.v1.movimentacaoBalanceteMensalDespesa
    - L170–179: Dados.contabilidade.v1.movimentacaoBalanceteMensalReceita
    - L180–188: Dados.contabilidade.v1.parametrosOrcamentarios, niveisRecursos, niveisOrganogramas, recursos, organogramas
    - L189–195: Dados.contabilidade.v1.saldosDisponibilidadeRecursos
    - L196–208: Valores de `identificacao.tipo`
    - L209–215: Máscara da conta contábil
    - L216–224: Armadilhas (fontes)
  - L225–226: Execução da despesa e da receita
    - L227–236: Três jeitos de obter valores da execução
    - L237–265: Dados.contabilidade.v1.empenhos
    - L266–276: Anulação e complemento de empenho
    - L277–289: Liquidação, em liquidação e suas anulações
    - L290–297: Pagamento visto pelo Contábil (o que falta no Tesouraria)
    - L298–323: Dados.contabilidade.v1.movimentacaoContabilEmpenho
    - L324–340: Dados.contabilidade.v1.balanceteRestosDiario (restos a pagar)
    - L341–352: Balancetes de empenho e de dotação
    - L353–371: Retenções vistas pelo Contábil
    - L372–383: Vencimentos
    - L384–387: Dados.contabilidade.v1.recursosEmpenhosExercicios
    - L388–396: Subempenhos
    - L397–400: Dados.contabilidade.v1.empenhoItem
    - L401–409: Diárias
    - L410–428: Créditos adicionais e alterações orçamentárias
    - L429–440: Arrecadação de receita (o que falta no Tesouraria)
    - L441–444: Comprovantes da liquidação
    - L445–450: Filtros de estado e de número
  - L451–452: Relatórios fiscais (LRF, SICONFI, SIOPE, SIOPS)
    - L453–493: Os relatórios da LRF quase não consultam `Dados.*`: a fonte é um componente da Betha
    - L494–511: Dados.suite.licenciamento.v1.entidades (e Dados.contabilidade.v1.entidades)
    - L512–539: Dados.contabilidade.v1.movimentacaoBalanceteMensalDespesa (uso nos relatórios fiscais)
    - L540–552: Dados.contabilidade.v1.movimentacaoBalanceteMensalReceita (uso fiscal)
    - L553–564: Dados.contabilidade.v1.recursos (código TCE do recurso)
    - L565–570: Dados.contabilidade.v1.movimentacaoContabilEmpenho (limites, PCG do RJ)
    - L571–583: Dados.contabilidade.v1.ldo.* e loa.* (validação SICONFI)
    - L584–587: Dados.contabilidade.v1.programacaoFinanceiraReceitaLoa (metas de arrecadação)
    - L588–595: Folha do SIOPE / FUNDEB: funcionarioFolhaSiope, funcionarioFolhaSiope2021, funcionarioEmpenhoContabil
  - L596–618: Scripts
    - L619–638: `balanceteDinamico` e família (path params obrigatórios)
    - L639–646: Plano e configuração
    - L647–650: `registroContabil`
    - L651–657: Transparência
    - L658–663: Outras
- `artefatos/contabil/padroes.md` — Padrões que funcionam: Contábil (104 KB, 1129 linhas)
  - L7–18: Comece por aqui
  - L19–20: Demonstrativos da Lei 4.320, DCASP, balancetes, razão e diário
    - L21–32: Padrão: parâmetros típicos dos demonstrativos
    - L33–51: Padrão: entidades e consolidado
    - L52–62: Padrão: mês em período (datas para o balancete)
    - L63–84: Padrão: saldo anterior, débito, crédito, saldo atual e o "D/C"
    - L85–107: Padrão: nível e contas sintéticas
    - L108–117: Padrão: filtro por grupo e por conta contábil
    - L118–124: Padrão: conta corrente (recurso, credor, superávit)
    - L125–143: Padrão: livro diário
    - L144–153: Padrão: razão (saldo inicial + lançamentos + saldo corrido)
    - L154–171: Padrão: anexos orçamentários e balancetes da receita e da despesa
    - L172–189: Padrão: máscara e formatação de números
    - L190–195: Padrão: assinaturas
    - L196–208: Erros e esquisitices dos exemplos (não copiar)
  - L209–210: Execução da despesa e da receita
    - L211–217: Componentes importados (Contábil)
    - L218–229: Padrão: emissão pela tela × pelo Studio (Contábil)
    - L230–254: Padrão: nota de empenho
    - L255–270: Padrão: saldo da dotação na data do empenho
    - L271–305: Padrão: relação de empenhos (com restos)
    - L306–309: Padrão: histórico de um empenho (movimentação documento a documento)
    - L310–326: Padrão: liquidações pagas e a pagar (saldo da liquidação)
    - L327–344: Padrão: restos a pagar
    - L345–356: Padrão: troca de configuração de recursos entre exercícios
    - L357–365: Padrão: relação de retenções e status do recolhimento
    - L366–380: Padrão: extrato de consignações (saldo por retenção e recurso)
    - L381–390: Padrão: despesas em aberto por vencimento
    - L391–394: Padrão: diárias concedidas
    - L395–400: Padrão: créditos adicionais e decreto
    - L401–419: Padrão: bloqueios e desbloqueios com saldo (validado)
    - L420–423: Padrão: arrecadação com ou sem integração
    - L424–444: Erros e esquisitices nos exemplos (não copie)
  - L445–446: Relatórios fiscais (LRF, SICONFI, SIOPE, SIOPS)
    - L447–475: Padrão: fonte fina sobre componente da Betha (RREO, RGF, DCA)
    - L476–522: Padrão: a versão por ano
    - L523–546: Padrão: parâmetros e seus códigos
    - L547–571: Padrão: período (bimestre, quadrimestre, "até o mês", 12 meses)
    - L572–586: Padrão: entidades e consolidação
    - L587–598: Padrão: assinaturas (versão atual)
    - L599–602: Padrão: demonstrativo composto (RREO 14, RGF 6)
    - L603–621: Padrão: personalização da Custom sobre o relatório da Betha
    - L622–641: Padrão: tabela de máscara (relatório de limite sem componente: RJ)
    - L642–648: Padrão: SIOPS/SIOPE pelo balancete mensal
    - L649–652: Padrão: usar o componente fiscal num script (alerta de limite)
    - L653–656: Padrão: validação SICONFI (LDO/LOA)
    - L657–672: Erros e esquisitices que não devem ser copiados
    - L673–680: Incertezas (para quem revisar)
  - L681–682: Scripts
    - L683–705: Os 486 scripts por finalidade
    - L706–756: Padrão: script de fase de encerramento ou abertura (gera arquivos, não grava)
    - L757–778: Padrão: SIGFIS TCE-RJ (orquestrador fino + componentes por ano)
    - L779–798: Padrão: log de validações em HTML (`util.log`)
    - L799–834: Padrão: SICONFI (XBRL/XML por anexo)
    - L835–854: Padrão: SIOPE e SIOPS
    - L855–882: Padrão: DIRF
    - L883–901: Padrão: EFD-REINF/eSocial por componente (`ctb.efd.reinf.*`)
    - L902–934: Padrão: Transparência Fly (cadeia de scripts executados)
    - L935–951: Padrão: Transparência Cloud e Contas Públicas
    - L952–979: Padrão: VDC (verificações de consistência)
    - L980–1000: Padrão: e-Sfinge TCE-SC (SOAP)
    - L1001–1016: Padrão: Portal do Gestor (8 scripts, um por ano)
    - L1017–1056: Padrão: gravação em lote pelo service layer
    - L1057–1060: Padrão: API de tela (con-api-rest) com token de usuário
    - L1061–1064: Padrão: consultas e utilidades (só leitura)
    - L1065–1081: Notificações e log
    - L1082–1097: Arquivos e resultado (resumo)
    - L1098–1108: Erros nos exemplos (não copie)
    - L1109–1129: Scripts que gravam (não executar no cliente)

## artefatos/geral/

- `artefatos/geral/armadilhas.md` — Armadilhas comuns (todos os sistemas) (3 KB, 57 linhas)
- `artefatos/geral/bfc-fonte-dinamica.md` — Fonte dinâmica v2: esqueleto e API essencial (4 KB, 78 linhas)

## artefatos/geral/licoes/

- `artefatos/geral/licoes/2026-11-26-conferencia-via-suspender.md` — Ler valores de um script sem log: `suspender` (1 KB, 21 linhas)
- `artefatos/geral/licoes/2026-11-26-data-sem-aspas-no-criterio-texto.md` — Critério em texto: datas sem aspas (1 KB, 22 linhas)
- `artefatos/geral/licoes/2026-11-26-se-texto-vazio-e-verdadeiro.md` — Em BFC, `se (texto)` é verdadeiro para texto vazio (1 KB, 30 linhas)
- `artefatos/geral/licoes/2026-11-27-campos-adicionais-nao-vao-sozinhos.md` — `camposAdicionais` não pode ir sozinho em `campos:` (1 KB, 17 linhas)
- `artefatos/geral/licoes/2026-11-27-colunas-presas-no-salvar-e-adicionar-novo.md` — Colunas da fonte presas no parâmetro seguinte ("Salvar e adicionar novo") (2 KB, 19 linhas)
- `artefatos/geral/licoes/2026-11-27-copiar-fonte-agente-para-reaproveitar-parametros.md` — Copiar uma fonte `[AGENTE]` para reaproveitar os parâmetros (1 KB, 15 linhas)
- `artefatos/geral/licoes/2026-11-27-lista-dependente-de-outro-parametro.md` — Lista de um parâmetro filtrada por outro parâmetro (ex.: almoxarifados da entidade escolhida) (2 KB, 25 linhas)
- `artefatos/geral/licoes/2026-11-27-senao-com-chaves-na-mesma-linha.md` — `senao` precisa de chaves e na mesma linha do `}`; `it` não atravessa o bloco `se` (1 KB, 21 linhas)
- `artefatos/geral/licoes/2026-11-29-as-set-nao-e-permitido.md` — `[] as Set` não é permitido no BFC: use um mapa (2 KB, 31 linhas)
- `artefatos/geral/licoes/2026-11-29-campos-das-fontes-pela-api-de-metadados.md` — Campos de qualquer fonte `Dados.*` pela API de metadados (sem abrir o explorador) (2 KB, 31 linhas)
- `artefatos/geral/licoes/2026-11-30-conferir-resultado-de-script-em-memoria.md` — Conferir o arquivo gerado por um script sem baixar o zip (2 KB, 31 linhas)
- `artefatos/geral/licoes/2026-11-30-excel-com-colunas-dinamicas-crosstab.md` — Relatório em Excel com uma coluna por item variável (crosstab + XLSX) (3 KB, 34 linhas)
- `artefatos/geral/licoes/2026-11-30-jrxml-exige-secao-detail.md` — O Studio recusa .jrxml sem a seção `<detail>` (1 KB, 21 linhas)
- `artefatos/geral/licoes/2026-11-30-lista-estatica-grande-e-limpar-lista-multipla.md` — Lista estática com muitas opções (e valores padrão) e como esvaziar uma lista múltipla no diálogo de execução (2 KB, 31 linhas)
- `artefatos/geral/licoes/2026-12-01-ajuste-de-relatorio-que-so-existe-no-cliente.md` — Ajuste de relatório que só existe na base do cliente (2 KB, 22 linhas)
- `artefatos/geral/licoes/2026-12-01-jrxml-total-geral-em-pagina-propria.md` — .jrxml: total geral numa página própria sem cabeçalho, e contagem de pessoas distintas (1 KB, 21 linhas)
- `artefatos/geral/licoes/2026-12-02-parametro-com-padrao-ano-corrente.md` — Parâmetro "exercício" com padrão no ano corrente (1 KB, 23 linhas)
- `artefatos/geral/licoes/2026-12-03-linha-filtros-com-json-de-lista.md` — A linha "Filtros" mostra listas como JSON: limpe no jrxml (1 KB, 19 linhas)
- `artefatos/geral/licoes/2026-12-04-busca-digitada-em-lista-dinamica.md` — Busca digitada em lista dinâmica: só procura nas colunas de texto do campo "Filtro" (3 KB, 30 linhas)
- `artefatos/geral/licoes/2026-12-04-lista-multipla-indefinida.md` — Lista múltipla indefinida: o usuário digita os valores, e o script lê `.valor`, não `.selecionados` (2 KB, 26 linhas)
- `artefatos/geral/licoes/2026-12-04-texto-interpolado-em-contains-e-chave.md` — Texto com `${...}` não casa em `contains` nem em chave de mapa: use `.toString()` (1 KB, 23 linhas)

## artefatos/tesouraria/

- `artefatos/tesouraria/2026-11-29-anulacao-de-despesa-extra-sem-baixa.md` — Anulação de despesa extra sem baixa é cancelamento, não anulação de pagamento (2 KB, 31 linhas)
- `artefatos/tesouraria/2026-11-29-campos-do-pagamento-de-empenho.md` — Pagamento de empenho: o valor é `valorTotalPagamento`, e a baixa não tem data (2 KB, 30 linhas)
- `artefatos/tesouraria/fontes.md` — Fontes de dados: Tesouraria (curado) (33 KB, 265 linhas)
  - L8–19: O Tesouraria lê a Contabilidade
  - L20–59: Temas mais usados (53 exemplos: 37 relatórios, 16 scripts)
  - L60–68: Modelo do pagamento: pacote, documento e pagamento contábil
  - L69–80: Dados.contabilidade.v1.pacotesPagamentos
  - L81–96: Dados.contabilidade.v1.documentosPagamentos.*
  - L97–110: Pagamentos por documento: confirmado em demanda
  - L111–128: Dados.contabilidade.v1.pagamentosVinculosLiquidacoes
  - L129–136: Credor do empenho: quatro caminhos
  - L137–147: Despesa extra
  - L148–158: Retenções
  - L159–171: Arrecadações e anulações de arrecadação
  - L172–184: Contas bancárias da entidade
  - L185–196: Dados.contabilidade.v1.saldoBancario
  - L197–208: Conciliação bancária
  - L209–225: Dados.tesouraria.v1.movimentacoes.financeiras
  - L226–238: Dados.contabilidade.v1.transferencias
  - L239–245: Ordem cronológica de pagamentos
  - L246–250: Assinantes e responsáveis
  - L251–265: Outras fontes de apoio
- `artefatos/tesouraria/padroes.md` — Padrões que funcionam: Tesouraria (35 KB, 302 linhas)
  - L5–24: Esqueleto da fonte dinâmica
  - L25–45: Componentes importados
  - L46–59: Ler os parâmetros
  - L60–80: Nota emitida pelo sistema × pelo Studio (parâmetro `id`)
  - L81–104: Filtros de período, entidade e conta bancária
  - L105–127: Datas no critério
  - L128–133: Valores vazios e enums
  - L134–143: Listas grandes no `in (...)`: `collate`
  - L144–163: Padrão: notas de pagamento
  - L164–172: Padrão: relação de pagamentos e ordens bancárias (por pacote)
  - L173–188: Padrão: remessa bancária (CNAB 240 e OBN600) e retorno (OBN350)
  - L189–206: Padrão: conciliação bancária
  - L207–216: Padrão: ordem cronológica de pagamentos
  - L217–223: Padrão: transparência (extrato bancário para o Transparência Fly)
  - L224–229: Cabeçalho da entidade
  - L230–248: Assinantes
  - L249–257: Parâmetro obrigatório e resultado vazio: `suspender`
  - L258–274: Erros nos exemplos (não copie)
  - L275–283: Relatórios com efeito colateral
  - L284–302: Scripts que gravam (não executar no cliente)

## atendimentos/

- `atendimentos/perguntas-e-respostas.md` — Perguntas e respostas de atendimentos (0 KB, 11 linhas)

## contabil/

- `contabil/00-visao-geral.md` — Contábil Cloud — Visão geral (3 KB, 27 linhas)
- `contabil/01-configurando.md` — Contábil Cloud — Menu Configurando (6 KB, 64 linhas)
- `contabil/02-administrando.md` — Contábil Cloud — Menu Administrando (8 KB, 66 linhas)
- `contabil/03-executando.md` — Contábil Cloud — Menu Executando (18 KB, 195 linhas)
  - L8–9: Receita
    - L10–39: Arrecadações (Executando > Receita > Arrecadações)
    - L40–44: Lançamentos (Executando > Receita > Lançamentos)
    - L45–47: Devoluções de receita
    - L48–52: Alterações orçamentárias (receita)
  - L53–54: Controle
    - L55–65: Adiantamentos e diárias
    - L66–72: Dívidas (e precatórios)
    - L73–78: Contratos de rateio (consórcios)
    - L79–81: Prestação de contas de consórcios
    - L82–88: Prestação de contas de consórcio — Despesas (+Despesa)
    - L89–95: Ajustes extraorçamentários (Executando > Controle)
  - L96–97: Interações
    - L98–112: Interação com a Folha (Cloud/Desktop)
    - L113–120: Interação com o Tributos (Cloud)
  - L121–122: Despesa
    - L123–154: Empenhos (Executando > Despesa > Empenhos)
    - L155–161: Despesas extras (Executando > Despesa > Despesas extras)
    - L162–168: Alterações orçamentárias (despesa)
    - L169–172: Bloqueios e desbloqueios
  - L173–177: Programação financeira
  - L178–184: Artefatos (F4)
  - L185–191: Período financeiro
    - L192–195: Encerrar período / exercício
- `contabil/04-escriturando.md` — Contábil Cloud — Menu Escriturando (2 KB, 25 linhas)
- `contabil/05-relatorios.md` — Contábil Cloud — Relatórios (Gerenciador de relatórios / F4) (2 KB, 31 linhas)
- `contabil/06-encerramento-inicio-exercicio.md` — Contábil Cloud — Manual: Encerramento e Início do Exercício da Escrituração (4 KB, 49 linhas)

## planejamento/

- `planejamento/00-visao-geral.md` — Planejamento Cloud — Visão geral (1 KB, 10 linhas)
- `planejamento/01-administrando.md` — Planejamento Cloud — Administrando (específico) (1 KB, 10 linhas)
- `planejamento/02-planejando.md` — Planejamento Cloud — Planejando (PPA, LDO, LOA) (6 KB, 47 linhas)
- `planejamento/03-executando.md` — Planejamento Cloud — Executando (1 KB, 15 linhas)
- `planejamento/04-copia-pecas-virada.md` — Planejamento Cloud — Roteiro de cópia das peças (virada de exercício) (1 KB, 9 linhas)
- `planejamento/05-scripts-relatorios.md` — Planejamento Cloud — Scripts e Relatórios (2 KB, 17 linhas)

## prestacao-de-contas/

- `prestacao-de-contas/e-sfinge-sim-am.md` — e‑Sfinge (TCE‑SC) e SIM‑AM (TCE‑PR) (4 KB, 28 linhas)
- `prestacao-de-contas/efd-reinf.md` — EFD‑Reinf (Contábil Cloud → eSocial Cloud) (4 KB, 38 linhas)
- `prestacao-de-contas/siope-siops.md` — SIOPE e SIOPS (2 KB, 18 linhas)

## tesouraria/

- `tesouraria/00-visao-geral-configurando.md` — Tesouraria Cloud — Visão geral e Configurando (3 KB, 39 linhas)
- `tesouraria/01-administrando.md` — Tesouraria Cloud — Administrando (3 KB, 32 linhas)
- `tesouraria/02-remessas-cnab240-obn600.md` — Tesouraria Cloud — Remessas bancárias (CNAB240 / CEF e OBN600 / BB) (2 KB, 19 linhas)
- `tesouraria/03-operacao-executando.md` — Tesouraria Cloud — Operação do dia a dia (Executando) (9 KB, 62 linhas)
