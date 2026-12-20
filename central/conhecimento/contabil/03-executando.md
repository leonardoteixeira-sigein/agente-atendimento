# Contábil Cloud — Menu Executando

Fonte: https://contabil.ajuda.betha.cloud/contabil-cloud/ajuda/Executando

Concentra a execução orçamentária e financeira; todo lançamento contábil parte daqui.
Submenus: Receita, Controle, Interações, Despesa, Programação financeira, Artefatos, Período financeiro.

## Receita

### Arrecadações (Executando > Receita > Arrecadações)
- Lista orçamentárias e extraorçamentárias (tag **Extra**). Filtros: tipo; status Em elaboração / Anuladas. Ícone amarelo = campo obrigatório pendente.
- **Mais detalhes** e **Histórico** (relógio).
- **Widget Solicitações de arrecadações** — lotes vindos do **Tributos** (Cloud ou Desktop):
  - (i) pré-visualiza; (+) Adicionar solicitação = reconhece e escritura automaticamente; (seta) Descartar = remove sem reconhecer.
  - Descartar só quando o registro já existe no Contábil. No Tributos fica **Descartado** e NÃO pode ser reenviado → usar com cautela. Aprovado fica **Contabilizado**.
  - Erros de valor: corrigir por dedução/estorno e lançar de novo.
  - Inconsistências comuns:
    - *Configuração com inconsistências*: falta relacionar natureza da receita ↔ tributo (e deduções/descontos). Botão **Configurar**. No Contábil só se editam Receita e Dedução; Tributo e Desconto vêm do Tributos. Depois **reprocessar**.
    - *Conta bancária não encontrada*: cadastrar em Administrando > Contas e reprocessar.
    - *Tributo/Desconto não encontrado*: incluir com **+ Tributo** / **+ Desconto**.
- **Edição**: se a arrecadação já está vinculada a movimentação da **Tesouraria Cloud**, só edita a guia Campos adicionais e não pode excluir pelo Contábil. Se ainda pendente de reconhecimento na Tesouraria, pode editar/excluir.
- **Exclusão** (lixeira/histórico; aviso com Desfazer) ≠ **Anulação** (mantém registro com status Anulada; total ou parcial ≤ arrecadado; Motivo, Receita e Recursos obrigatórios).
- Engrenagem: Copiar (não recalcula itens ao mudar valor líquido), Emitir nota de arrecadação, Emitir relatório; notas em lote pela impressora.
- Pesquisa: Pesquisar, Pesquisa avançada (funil), Filtros padrão, Filtros dados adicionais (lógica OU); filtros podem ser salvos.
- **F4 (Assistente)**: notas, relatórios e demonstrativos (também em Executando > Artefatos > Relatórios). Modelos personalizados são feitos pela Revenda/Filial no **Gerenciador de relatórios** (Utilitários).

#### Cadastrar arrecadação orçamentária (+ Arrecadação)
- Data: sugere a do último registro (editável).
- Transação: forma de recebimento (crédito em conta, dinheiro, cheque…), pode cadastrar na hora.
- Conta bancária: seleção automática se só houver um tipo.
- Receita: da LOA (Planejamento) ou de *Receitas não previstas na LOA*. Recursos sugeridos pelo **Desmembramento de receitas**. Se a receita já foi **lançada**, marcar o campo próprio para não duplicar VPA e Crédito Tributário a Receber.
- Escrituração automática: Caixa/Banco, contas orçamentárias e de controle, baixa do crédito tributário.
- **+ Dedução**: transferências constitucionais, restituições, renúncias (cadastro compartilhado com a Tesouraria).
- Mais opções: Contrato, Convênio, Credor, Dívida (Convênio e Credor juntos).
- Ao salvar pode emitir nota; Salvar / Salvar e adicionar novo.

#### Arrecadação extraorçamentária
- **+ Receita extraorçamentária**. Cadastradas em Administrando > Controle. Tipos: ARO, depósito, consignação, transferência financeira, duodécimo, pagamento antecipado, outros.

### Lançamentos (Executando > Receita > Lançamentos)
- Lançamento da receita (direito a receber com devedor identificado), não a arrecadação.
- Ações: + Lançamento, Histórico, Anular, Editar, Copiar, Excluir.
- Widget **Solicitações de lançamentos** (Tributos): Configurar, Adicionar, Descartar.

### Devoluções de receita
- + Devolução; Editar, Excluir, **Pagar**, Emitir nota. Filtros Todos / Pago / A pagar.

### Alterações orçamentárias (receita)
- Altera a LOA na execução e cria receitas não previstas. Status A sancionar / Sancionada.
- + Alteração: tipo (Administrando > Cadastros auxiliares), finalidade, receita, impacto (aumento/redução), valor. Soma dos recursos = valor da receita.
- **Sancionar** (martelo): data de publicação + ato autorizador. **Reabrir** volta para A sancionar.

## Controle

### Adiantamentos e diárias
- Só aparecem empenhos com indicador de adiantamento/diárias **empenhados, liquidados e pagos**.
- Status: A prestar contas, Em prestação de contas, Encerrado, Devolvido. Cartão corporativo: cadastrar antes em Lupa > Cartão Corporativo.
- **Tramitar**: Prestar contas / Devolver valor não utilizado.
- Configuração (engrenagem) de prazos (dias após pagamento ou data DD/MM):
  1. prazo de prestação ≥ prazo de utilização;
  2. se data final de prestação preenchida, a de utilização também;
  3. prestação não pode ser anterior à utilização;
  4. "Somente dias úteis" exige configuração de dias úteis no exercício;
  5. dias: até 3 dígitos, > 0.

### Dívidas (e precatórios)
- Filtros Todos / Com saldo; ícone $ mostra saldo. Campo **Data** = data de corte do cálculo (útil para conferir saldo físico × contábil e **Anexo 2 do RGF**).
- **Tipo da dívida** é crítico (impacta RGF Anexo 2, exceto PR). Tipos em Administrando > Cadastros auxiliares > Tipos de dívidas. Editar/excluir só no exercício logado.
- Engrenagem: Incorporar juros, Incorporar encargos, Acrescer principal (ex.: refinanciamento), Cancelar (total/parcial; opção "Dívida reconhecida").
- **+ Precatório** (seta ao lado de + Dívida): Acrescer valor (atualização monetária), Cancelar.
- Precatórios de pessoal em conta especial: empenha/liquida/paga e pode trocar credor para o Tribunal de Justiça.

### Contratos de rateio (consórcios)
- Só para entidade com natureza jurídica **Consórcio** (cadastro de Entidades). Entidades migradas muitas vezes não têm o campo → rotina não aparece.
- Controle de saldo ativo por padrão; parâmetro "Não checar existência de saldo…" desativa geral ou por contrato. Com controle, ente consorciado só empenha/liquida/paga com saldo.
- Data no exercício logado; entes obrigatórios, sem duplicidade; Percentual ↔ Valor com **Recalcular os percentuais**; pode vincular despesas (sugeridas no empenho).
- **Aditivar** e **Anular**: percentuais somam 100%; vão para Escriturando > Escriturações de documentos.

### Prestação de contas de consórcios
- Acompanha prestações de contratos com objeto "Contrato de rateio (Consórcios públicos)".

### Prestação de contas de consórcio — Despesas (+Despesa)
- Obrigatórios: Consórcio, Contrato, Recurso, Função, Subfunção, Natureza da despesa. Número opcional (último + 1).
- Consórcio = credor com natureza jurídica **1210** (Consórcio Público de Direito Público). Contrato vem do sistema **Contratos**, filtrado pelo credor e objeto "Contrato de rateio (Consórcios públicos)".
- Após salvar: Tramitar > Prestar contas — mensal (Empenhado, Liquidado, Pago), com anexos.
- **Ordem cronológica**: não aceita competência anterior à última prestação (ex.: após Maio/24, Março/24 é bloqueado).
- Documentos são escrituráveis (mapeamentos, regras de documentos, contas correntes, equivalências).

### Ajustes extraorçamentários (Executando > Controle)
- Tipo Entrada (para mais) / Saída (para menos). Valor calculado pelo quadro Recursos. Classificação conforme Categoria (Receita ou Retenção).
- Credor facultativo (só ativos). Categoria Retenção habilita Empenho (facultativo). **Não pode informar Credor e Empenho ao mesmo tempo.**
- Entradas alteram o saldo em **Origens a pagar** e aparecem nas origens de Despesas extras.
- Sujeito ao Período financeiro (dias não úteis, períodos encerrados).
- Documentos escrituráveis: "Ajuste extraorçamentário" e "Ajuste extraorçamentário: Recurso".

## Interações

### Interação com a Folha (Cloud/Desktop)
- Gera empenhos, liquidações e despesas extras; envia dados ao **SIOPE**. Configuração replicada a cada exercício.
- Local: Empenhos > widget **Solicitações de folha de pagamento** > Configurar.
- Ordem: 1) importar a folha; 2) configurar eventos (widget mostra inconsistências); 3) criar organizadores e relacionamentos; 4) gerar pelo **+**.
- Eventos: vincular **Organizador** (obrigatório). Proventos podem ser "pagamento extraorçamentário antecipado" (ex.: salário-família), compensado no encargo patronal via retenção.
- Descontos: "deduz do valor bruto do empenho" → empenho líquido. Desligado → desconto pode virar despesa extra por retenção. "Pagamento antecipado" em Desconto exige "deduz do valor bruto" ativo.
- Relacionar despesas: Despesa, Desdobramento, Recurso, Credor, Organogramas, Vínculos. **Erro de duplicidade**: mesma combinação Organograma + Vínculo não pode repetir.
- Retenções: sem credor na retenção → liquidação que gera despesa extra exige credor no cadastro da liquidação. Alerta amarelo = só liquidações/retenções (empenhos já reconhecidos). Alerta vermelho = interação única empenho+liquidação+retenção, exige credor na retenção.
- Encargos (inclusive RPPS) também exigem relacionamentos.
- Parâmetros: "Gerenciar pagamentos antecipados e origens extraorçamentárias" (sem ele, "Gerar despesas extras" fica desabilitado); "Gerar empenhos agrupados pela despesa"; "Gerar comprovante na liquidação" (número MMAAAA; erro no comprovante deixa a liquidação pendente).
- Despesas extras automáticas: pagamento antecipado → sempre (sem origens). Demais retenções (ex.: INSS) → só onde se **retém na liquidação**; quem retém no pagamento cadastra manualmente.
- Bloqueios na geração: credor ausente na retenção; período financeiro encerrado.
- **Vincular e efetivar liquidações manuais**: substitui a liquidação rascunho pela manual.
- Envios não se substituem; descartar o que não foi empenhado.

### Interação com o Tributos (Cloud)
- Prestação de contas exige: PR já vigente (2024); SC a partir de jan/2027.
- **Data de corte** = mês inicial; não integra movimentos anteriores. Pendências anteriores devem estar tratadas antes.
- Conferência: Tributos (Demonstrativo de Saldo de Dívida Ativa; Saldo de Lançamento) × Contábil (Comparativo receita lançada × arrecadada no F4; Balancete dinâmico, coluna Saldo final).
- Divergência de balancete → lançamento contábil manual (Escriturações de documentos > +Lançamento contábil) na data do relatório. Divergência de receita lançada → lançamento manual de receita na data do relatório.
- Sem cadastro de receita lançada → **carga inicial obrigatória**.
- Dívida Ativa: comparar balancete × relatórios e ajustar manualmente. Meta: saldo cadastral = contábil = Tributos.

## Despesa

### Empenhos (Executando > Despesa > Empenhos)
- Etapas: 1-Emitido, 2-Liquidações (Em liquidação/Liquidado), 3-Pagamentos. Filtros rápidos: Todos, A liquidar, A pagar, A comprovar (combináveis, ex.: Restos + A liquidar).
- Botão **$**: empenhado, pago, a pagar; no ano seguinte aparece como restos. **Ver posição até 31/Dez** para conferir inscrição em RP. Resumo $ no rodapé bate com o Balancete da despesa.
- Edição só no exercício da emissão. Subempenho: tramitações ficam no histórico do subempenho.
- **Anulação na ordem**: pagamento → liquidação → empenho.
- Pesquisa avançada: credor, CPF/CNPJ, especificação, número, comprovante (posição de NF → ícone Resumo do saldo), convênio, despesa, recurso, natureza, marcadores, organograma, subfunção, conta, identificador.

#### +Empenho
- **Identificador**: Adiantamento, Convênio, Credor, Diária, Dívida, Folha, Precatório, Contrato, Processo administrativo (o vínculo deve existir antes). Identificador errado = escrituração errada.
- Despesa/desdobramento mostram saldo. Checkbox **Lançada** quando o fato gerador já foi reconhecido (ex.: 13º).
- Despesas vêm da LOA ou de Despesas não previstas na LOA.
- Marcadores: relatórios, SIOPS, COVID-19 (Transparência).
- Tipo: **Ordinário** (valor fixo, pagamento único), **Estimativo** (água, energia, combustível), **Global** (contratual parcelado, ex.: aluguel).
- Botões: Salvar; Salvar e iniciar a liquidação; Salvar e liquidar; Salvar e reter; Salvar e copiar.

#### Liquidação
- Iniciar liquidação (comprovantes, retenções, data/valor) → Tramitar > Liquidar (devedor, comprovantes, vencimentos, retenções).
- Retenção orçamentária: credor, "Lançada"; com receita vinculada, recursos sugeridos pelo Desmembramento; recursos diferentes do empenho exigem conta bancária de cada.
- Retenção extraorçamentária: recurso sugerido pelo empenho; alteração manual exige conta.
- **Ordem de baixa**: conta do credor e conta pagadora (usadas na Tesouraria).
- Retenções afetam DFRs, integridade de contas bancárias e escrituração.
- Assinatura digital (NoPaper, licença): verde = assinado; amarelo = aguardando; vermelho = recusado.

#### Pagamento
- Tramitar > Pagar > +Adicionar: Transação, Recurso, Valor da baixa.
- Transação **Ordem bancária** exige conta do credor e da entidade; credor incompleto deve ser finalizado antes.
- Anexos até 10 MB (PDF, DOC/DOCX, RTF, TXT, HTML, XLS/XLSX, JPG, PNG). Não permitido em período encerrado, salvo liberação em Período financeiro > Pagamento de empenhos > Documentos anexos.

#### Empenho complementar (exclusivo **Bahia**)
- Tramitar > Complementar valor (Data ≥ data do empenho, Valor, Motivo, Vencimentos). Só empenhos do exercício corrente; permitido mesmo liquidado/pago/com subempenho. Pode ser restrito por permissão.
- Complemento: edita/exclui, não anula.

### Despesas extras (Executando > Despesa > Despesas extras)
- Desembolsos que quitam ingressos extraorçamentários (consignações, cauções etc.).
- Classificação lista as origens de **Origens a pagar**; a origem deve ter o **mesmo recurso** da classificação.
- Gerenciamento de origem: ver empenhos de origem, vincular, descartar, excluir. Origens permanecem na virada do ano (MCASP).
- Identificador: Folha (só marcador) ou Contrato (ex.: devolução de caução).
- Anulação não exige estar logado no exercício da tramitação.

### Alterações orçamentárias (despesa)
- Dependem da LOA e de Despesas não previstas na LOA. Fluxo: 1-Créditos em elaboração → 2-Propostas → 3-Enviado ao legislativo → 4-Sancionada.
- Widget Solicitações de despesas (status "Enviada p/ alteração orçamentária"): histórico, adicionar crédito, devolver.
- +Crédito: "Não considerar para os limites" ignora limites da LOA (Planejamento Cloud). **Erro comum: não salva sem recurso vinculado na despesa e na origem.**
- Sancionar exige Ato autorizativo, Ato de abertura e Data (pode copiar o ato da LOA). Reabrir volta para Em elaboração. Parecer só na fase 1.
- Propostas: tipo Crédito ou Origem; Gerar / Gerar e concluir / Gerar e enviar ao legislativo / Gerar e sancionar.

### Bloqueios e desbloqueios
- Vermelho = total, amarelo = parcial. Solicitações vindas de **Compras (Cloud)** e **Contratos**; opção "Efetivar automaticamente".
- +Bloqueio: Despesa + documento de origem (Solicitação de compra/fornecimento, Processo administrativo, Contratação). Valor ≤ saldo da despesa. Desbloqueio pelo cadeado (total/parcial).

## Programação financeira
- Receitas e Despesas: status Programada / A programar. Pré-requisito: cadastro sem inconsistências (não depende de LOA sancionada).
- Valor mensal por recurso limitado à meta; Ratear por 12 meses; Apagar; Marcadores (SIOPE); sincroniza com Planejamento Cloud (LOA > Receitas).
- Balancete da despesa com Colunas = "Programado mensal" mostra a programação.

## Artefatos (F4)
- Relatórios e scripts compartilhados. Lista/Pastas, tags, favoritos. Formatos: PDF, XLS, DOCX, ODS, ODT, CSV, TXT, HTML.
- Opções: abrir ao finalizar, pública, enviar para assinatura, e-mail, armazenar em Documentos (só sem assinatura).
- Resultado no sino (Notificações). Cancelar só durante execução.
- Parâmetros salvos não são versionados: campo novo vem em branco.
- **Agendar**: opções → recorrência → notificações → resumo (agendamento sistêmico exige admin). Gerenciador de extensões > Agendamentos.

## Período financeiro
- Cadeado verde = encerrado; amarelo = parcial; cinza = aberto. Histórico com usuário.
- Configurações (admin): **Período aberto de movimentação** (janela de cadastros); **Reabrir com escrituração encerrada** (se desmarcado, reabrir antes em Escriturando > Períodos); **Somente dias úteis** por cadastro; **Campos desbloqueados** em período encerrado (ex.: Marcadores, Campos adicionais).
- Enumeração: Despesas extras com número automático; Empenhos com numeração **Cronológica** (empenho 2 em 08/03 impede empenho 3 em 07/03).
- **Iniciar exercício** (seta ao lado de Encerrar): copia saldos iniciais, cadastros, contas, deduções, parâmetros. Reexecutar atualiza saldos se houve movimento no ano anterior.
- **Encerrar exercício**: mensal (bloqueia movimentações) e anual.

### Encerrar período / exercício
- Executando > Período financeiro > **Encerrar**: data limite + Motivo. Opção **Anular empenhos estimativos com saldo** só habilita se a data for o último dia do mês; anula estimativos do exercício com saldo não liquidado/subempenhado.
- **Reabrir** (seta ao lado de Encerrar > Reabrir período encerrado): "A partir de" + Motivo. "Permitir inserir novas movimentações" desmarcado = só altera/exclui; marcado = permite incluir.
- **Encerramento anual**: antes, verificar documentos não escriturados e validações com status Erro em 31/12 (Escriturando > Escriturações de documentos). Encerrar com 31/12 + Motivo (opcional anular estimativos). Depois conferir saldos orçamentários, financeiros e contábeis e encerrar o período contábil.
