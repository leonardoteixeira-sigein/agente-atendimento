# Contábil Cloud — Relatórios (Gerenciador de relatórios / F4)
Fontes: .../contabil-cloud/ajuda/relatorios/balancetedereceita e .../extratoderecursos

Relatórios são **dinâmicos**: o resultado depende dos parâmetros. Salvar parâmetros: seta ao lado de Executar > Salvar parâmetros (ficam em "Parâmetros salvos"). Aba Opções > CSV para tabela.

## Balancete Bancário
- Parâmetros: Detalhar contas por (recursos, tipo de aplicação…), Agrupar por (tipo, recurso, banco), Conta bancária, Tipo (Ordinário/Vinculado), Categoria (Principal/Superávit), **Nível do recurso + Conteúdo** (ex.: nível 2, conteúdo **540 = FUNDEB**, para SIOPE/SIOPS).
- Conferência: Saldo anterior = saldo do mês anterior; Saldo atual = Balancete Dinâmico (Conta corrente / Destino de recursos).
- **Causas de divergência**: arrecadações/pagamentos/anulações pendentes de reconhecimento na **Tesouraria** ("Pendência da Contabilidade"); escriturações desatualizadas/descartadas; mês aberto com documentos não escriturados ou inconsistentes.

## Balancete da Receita — visões
| Visão | Parâmetros |
|---|---|
| Arrecadado bimestral por recurso | Colunas: Arrecadado bimestral (Líquido); Agrupar: Recurso |
| Transferência financeira recebida por entidade | Consolidado; Tipo da receita extraorçamentária |
| Lançado mensal por órgão | Consolidado Sim; Colunas Lançado mensal; Agrupar Organograma |
| Lançado × arrecadado | Colunas: Comparativo lançado/arrecadado |
| Dívida ativa arrecadada | Natureza da receita |
| Repasses ao FUNDEB | Arrecadado (Líquido); naturezas nível 5; Dedução FUNDEB |
| Recebimentos FUNDEB | Arrecadado; Nível do recurso 2; Conteúdo 540 |
| Por categoria/origem/espécie | naturezas nível 3; listar sintéticas |

## Balancete de Verificação
- Grupo(s), Conta contábil, Lote/Conta corrente/Componente/Conteúdo (saldos por fonte), Total do ativo financeiro e permanente por entidade, **Verificação da MSC** (confere a Matriz de Saldos Contábeis por conta corrente).

## Extrato de recursos — visões
1. Movimentações bancárias por tipo (Agrupar; Conta bancária)
2. Disponibilidade financeira do FUNDEB — Anexo 8 RREO/MDE (Nível/Conteúdo do recurso)
3. Movimentações do empenho por recursos (Número do empenho)
4. Fluxo financeiro das emendas parlamentares
5. Composição da consignação por recurso (Retenção)
