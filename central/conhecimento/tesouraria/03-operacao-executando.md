# Tesouraria Cloud — Operação do dia a dia (Executando)
A Ajuda da Tesouraria não tem uma página "Executando". Este arquivo reúne o que as **Novidades** (2023–2026) descrevem sobre as telas operacionais. Fonte de cada item: https://contabil.ajuda.betha.cloud/tesouraria/Novidades/AAAA/mes

## Mapa de menus (Executando)
- **Processos > Arrecadações** (orçamentária e extraorçamentária; Histórico > Anular).
- **Processos > Pagamentos**: guias **A pagar** e **2 – Pago**; Pagar; Anular pagamento; Pago > Reabrir; Configurando parâmetros; remessa bancária.
- **Processos > Ajuste de recursos**.
- **Bancários > Gestão** (gestão bancária): +Saldo (saldo inicial), +Aplicação, +Resgate, +Depósito, +Saque, +Ajuste, Valorização/Desvalorização do RPPS (seta ao lado de +Aplicação), botão **Gerar saldos iniciais**.
- **Bancários > Transferências** (+Transferência, com organograma de origem e de destino).
- **Bancários > Conciliações / Conciliação bancária**.
- Devoluções de receita: Outras opções > Pagar.
- Widget **Pendências da contabilidade**, nas guias Pagamentos > Pago e em Arrecadações.

## Arrecadações
- Arrecadação orçamentária: ao escolher a receita, o sistema sugere recursos, deduções e identificador (contrato, convênio, dívida, credor, contrato de rateio) a partir do **Desmembramento de receitas**, buscando da natureza mais analítica para a mais sintética (2026/maio).
- Receita extraorçamentária: sugere o credor vinculado e, se houver exatamente um, o organograma (2026/maio).
- Arrecadação extraorçamentária: o botão **Copiar** no campo Valor soma as classificações (2026/junho).
- Filtro por emendas parlamentares na pesquisa avançada (Mais filtros): exige exercício e só lista emendas federais e estaduais (2026/maio).
- Combinação natureza × recurso/dedução: o controle do TCE‑SC pode ser liberado pelo parâmetro "Permitir movimentar recursos não combinados à respectiva natureza da receita" (Administrando > Controle > Recursos > Configuração de recursos). Sem ele marcado, a combinação continua controlada (2025/junho).
- Anulação de arrecadação (Histórico > Anular): checkbox "receita lançada" refletindo a arrecadação de origem; também vale para o widget de Solicitações de arrecadações (2025/dezembro). A nota de anulação mostra o Motivo (2025/fevereiro).

## Pagamentos
- **Responsável** no pagamento só aparece com o parâmetro Responsáveis = "No pagamento (do empenho e despesa extra)" (2025/fevereiro).
- **Contrato de rateio**: o pagamento é bloqueado se o ente consorciado não tiver saldo; o sistema sugere o valor de cada ente limitado ao saldo (2025/agosto). O campo "Entes consorciados" fica habilitado mesmo após o encerramento do período financeiro (2025/setembro).
- Conta do credor: só aparecem contas **ativas** (data de encerramento ≥ data do movimento), em Pagamentos e Devolução de receita (2026/maio).
- Especificação do pagamento (empenho ou subempenho): parâmetro em Pagamentos > Configurando parâmetros. Em pagamentos agrupados de duas ou mais liquidações, "Trocar especificação" não fica habilitado (2026/julho).
- Ambiente A pagar: mostra a dotação do empenho em todas as etapas, com filtro por número da despesa. Depois da atualização, é preciso restaurar e reconfigurar a visualização (2026/julho).
- **Anulação de pagamento**: o quadro Baixa é editável. O campo Conta bancária nas retenções é **obrigatório** por recurso, sugerido pela baixa ou pelo recurso de origem. Conta e recursos só mudam com o período financeiro aberto (2026/outubro).
- Assinatura digital da nota de pagamento (NoPaper): ícone verde = todos assinaram; amarelo = aguardando; vermelho = recusado (2025/outubro).
- **PIX**: chaves no credor (guia Contas bancárias > +Chave; CNPJ só uma vez; estrela = favorita) e transação PIX em Transações financeiras. **O pagamento via PIX ainda não está liberado** (previsto para empenho, subempenho, despesa extra e devolução de receita) (2026/dezembro).

## Remessa bancária
- Layouts CNAB240 e OBN600 estão em `02-remessas-cnab240-obn600.md`.
- **Remessa em lote** (2026/agosto, outubro e novembro): na guia **Pago**, selecionar um ou mais pacotes de ordem bancária e clicar em **"Gerar remessa bancária"** (ao lado da impressora). Todos os pacotes precisam ser da **mesma conta bancária**. "Gerar arquivo único" junta tudo num arquivo com um lote por pacote; sem essa opção, gera um arquivo por pacote. O arquivo leva o número da conta. O caminho antigo (engrenagem > Remessa bancária > Gerar arquivo de envio) será desabilitado.
- Campos adicionais: o valor do cadastro do pagamento prevalece; se estiver vazio, vale o da configuração da remessa; se ambos estiverem vazios, vale a regra do script. **Scripts personalizados precisam ser adaptados** para receber a lista de pacotes.
- Scripts OBN600 ("Geração Sequencial" e "BB Pgto Fornecedores") exigem a variável **CHAVE_INTEGRACAO** nas variáveis de ambiente (2025/fevereiro).

## Gestão bancária
- Aplicação, resgate, depósito, saque, ajuste, saldo inicial e ajuste de recursos aceitam organograma (facultativo; só organogramas em uso), enviado à escrituração (2026/março, voltado ao CE).
- **Gerar saldos iniciais** (Bancários > Gestão): exclui os saldos gerados automaticamente e recria os saldos do ano anterior, aplicando o De x Para de recursos. Usado quando a configuração de recursos mudou de um exercício para o outro (2023/dezembro).
- **Valorização/Desvalorização do RPPS**: é só demonstrativa e não altera o saldo financeiro real. A soma por recurso deve igualar o total. Não aceita período encerrado e, com controle diário, exige movimento aberto (2026/julho). Pode ser descartada em lote na conciliação (2026/agosto).
- Conta tipo Aplicação exige ao menos um tipo de aplicação. O sistema alerta quando a conta ou aplicação está **sem conta contábil** vinculada (2026/janeiro).

## Conciliação bancária
- **Critério padrão** (2026/outubro), em três regras sucessivas sobre o "saldo a conciliar": (1) um para um, por data e valor; (2) soma do pacote de pagamento (se bater com mais de um item do extrato, fica para conciliação manual; anulações não entram); (3) soma do dia (só dentro do mesmo dia). Scripts personalizados **não recebem** essas regras.
- Pendências (Conciliações > Editar): gravação automática, sem botão Salvar.
- **Conciliação em lote** (Mais > "Adicionar conciliação em lote"): copia só conciliações concluídas sem outra aberta na mesma conta. As novas nascem "Em elaboração" com saldo de extrato zerado, sem pendências nem anexos (2026/julho).
- Parâmetro **"Restringir movimentação bancária em período conciliado"** (2026/agosto e julho): bloqueia baixas, retenções, anulações, reabertura de pagos, arrecadações e o reconhecimento de pendências da contabilidade em período já conciliado.
- **Conciliação por fonte de recurso** (2026/dezembro): ativada por padrão no **PR** (exigência do SIM‑AM). Na classificação parcial, o sistema sugere as fontes proporcionalmente (ajuste pelo botão CP). O botão Conciliar fica desabilitado se houver fonte inexistente, valor zero ou acima do saldo, ou soma diferente do total.
- Relatórios: Resumo das conciliações bancárias (F4). **Razão analítico – Conciliação bancária** exige datas no mesmo exercício (2025/fevereiro).

## Relatórios úteis (F4 / Gerenciador de relatórios)
- Boletim de movimentação geral (por período), Relação de pagamentos do Tesouraria (considera anulações), Relação de liquidações emitidas / pagas e a pagar / anuladas, Relatório de ordens bancárias (filtros de conta e organograma) (2023 e 2024/dezembro).

## Integrações e configurações técnicas
- **Chave de integração para scripts** (obrigatória desde 31/01/2025): Gerenciador de acessos > Integrações > +Integração ("Integração através da ferramenta de scripts"), uma por entidade. Depois, F4 > Gerenciador de extensões > Variáveis de ambiente: **BTH_TESOURARIA_CHAVE** (ou BTH_CONTABIL_CHAVE / BTH_PLANEJAMENTO_CHAVE) com o identificador gerado. Sem isso, scripts padrão param de funcionar (2025/janeiro).
- Devolução de receita com débito em conta: vai direto para Pago ou para Pendências da contabilidade, conforme o parâmetro de reconhecimento automático (2026/julho).
- Gerenciador de acessos: é possível revogar criar, editar e remover em Contas bancárias; o usuário passa a ver os dados só para leitura (2026/agosto e outubro).
- Integração com o Governo Digital BPM (envio automático só com licença Conecta) (2026/outubro).
- PR: arquivos MovimentoDiarioCaixa e EstornoMovimentoDiarioCaixa no SIM‑AM 2026 (2026/outubro).
- CNPJ alfanumérico em credores e organogramas, só para novas inscrições (2026/junho e julho).
- O Id da integração pode ser copiado nos widgets e pesquisado em Executando > Interações (2025/dezembro).
