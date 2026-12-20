# e‑Sfinge (TCE‑SC) e SIM‑AM (TCE‑PR)
Fontes: .../contabil-cloud/prestacao-de-contas/e-sfinge-online e .../sim-am

## e‑Sfinge (SC)
Fluxo: cadastrar (Planejamento, Contábil, Tesouraria, Controladoria) → atender críticas (erro impede gravar; aviso não) → validar em Escriturando > Períodos → corrigir/reescriturar → enviar (regras CON validadas antes).
Pré-requisitos e CONs frequentes:
- Atos com ementa, publicidade, sanção, anexos. PPA com Audiência pública; LDO/LOA com audiência no 1º mês (CON 004/012/032).
- Processo licitatório enviado (Atos Jurídicos) antes do empenho (CON 163). Contrato na arrecadação de operação de crédito interna (2.1.1).
- Naturezas, recursos, contas e naturezas de despesa nas tabelas do TCE‑SC. Conta bancária/agência com dígito e município (CON 2025).
- Comprovantes da liquidação ≥ valor liquidado (CON 166/167). Origem e fonte em suplementação/crédito especial (CON 159).
Erros e soluções:
- Empenho fora da ordem cronológica → ajustar número/data. Quebra de sequência (CON 063) → corrigir números (ou desmarcar a validação em Configurar enumeração).
- Pagamento antes do empenho (RNE 094) → ajustar data. Valor acima do saldo (CON 054–056, 160).
- Desembolso do Plano Único ≠ pagamento (CON 064); lançamento desbalanceado (CON 145/148) → igualar D/C e reescriturar.
- Natureza de receita × fonte incompatível (CON 046, 216, 644) → corrigir combinação.
- Registro já enviado ao e‑Sfinge fica **travado** para alteração (empenho, liquidação, pagamento, estornos).
- Saldo físico × contábil por empenho (CON 139) → validação "Execução orçamentária da despesa: saldo físico versus saldo contábil por empenho".
- Balanço financeiro/superávit/DDR (CON 301, 200–203, 600) → seguir relatório de validação.
- Saldo na conta 7011 (CON 217/293) → zerar antes de dez/2026 (C.O. extinto em 2027). CON 602/603 viram impeditivas em dezembro (intraorçamentárias).
- Alteração por excesso/operação de crédito sem reestimativa (CON 310) → vincular a receita.
- Dedução FUNDEB ≠ 20% (CON 210–215), tolerância R$ 100. Conta corrente com saldo no encerramento (CON 219–233) → zerar.
- Conta bancária não enviada (CON 220) → enviar cadastro antes. Folha sem registro no mês (CON 640) → ≥ 1 liquidação natureza 11 ou crédito na 86331.

## SIM‑AM (PR)
1. Prestação de Contas > Gerenciador de scripts > script do exercício (favoritar). Parâmetros: Módulo (vazio = todos), Gerar e validar / só validar / só gerar, Tipo de envio (Mensal: mês; Diário: datas), Assunto/Exceto assunto. Executar (ou Agendar/Salvar parâmetros) → Resultado.
2. No SIM‑AM: Envio (.zip do **Validador**) → Processamento → Consulta (Solicitar selecionados > Atualizar) → Verificação → **Fechamento** (só com todos **Aceito**) → Declarações.
Pré-requisitos: críticas [SIM‑AM] e validação de encerramento só para entidades do PR; campos adicionais (codigo_tce, Tipo de baixa de responsabilidade, Tipo de diária); movimentação bancária por fonte **administrada** (contas com "Registrar movimentos somente neste recurso? = Sim"); validar período ao longo do mês; respeitar ordem de validação (erros em cascata).
Erros: arquivo recusado (não .zip/não do Validador); "Não é possível realizar o fechamento do mês porque existem erros…" (há Recusados); remessa fechada → Solicitação de exclusão / Reabertura (liberação do TCE); conta inativa (vigência); fonte ≠ administradora/movimentadora; liquidação parcial de combustíveis/pneus exige quantidade; empenho de dívida exige etapa "Em liquidação"; comprovantes sem duplicidade e somando o liquidado; NF a partir de 01/09/2025: NF‑e código 43, NFS‑e 44.
