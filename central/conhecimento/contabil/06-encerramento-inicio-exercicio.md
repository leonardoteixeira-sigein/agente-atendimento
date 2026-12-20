# Contábil Cloud — Manual: Encerramento e Início do Exercício da Escrituração
Fonte: https://contabil.ajuda.betha.cloud/contabil-cloud/Manuais/encerramento-e-inicio-do-exercicio-da-escrituracao

## Preparação
- **Planejamento**: LOA **sancionada e enviada para escrituração** (grupos 5 e 6 — botão Enviar); cópias de PPA/LDO/LOA feitas. Saldos orçamentários vão ao Contábil e ao Compras com a sanção.
- Funcionais: manter ou duplicar. **Naturezas: recomendada nova configuração.** Recursos: manter a do ano anterior. Plano de contas: duplicar se houve mudança.
- De x Para Naturezas de receita × Recursos × Tipos de dedução (fonte `naturezasReceitasPadronizadasTC.busca`): o sistema bloqueia combinações não aceitas pelo TCE.
- Responsabilidades: plano de contas, equivalências e cópias = Gestão de Produtos Betha; agrupadores, contas correntes e eventos = Revendas/Filiais (SC e PR = Gestão de Produtos).

## Ordem das etapas
1. Encerrar **Período financeiro** em 31/12.
2. Tratar **Despesas extras** e **Origens a pagar** de anos anteriores.
3. Encerrar **Período contábil** (Escriturando > Períodos).
4. Conferir lançamentos de encerramento.
5. **Iniciar Período financeiro** (cópias e ativações).
6. **Desativar cadastros** do exercício anterior.
7. **Iniciar exercício contábil** (Escriturando > Períodos).
8. Conferir lançamentos de início.

## Despesas extras / Origens a pagar
- Anular despesas extras "A pagar" (só se vinculadas ao exercício) para que voltem às Origens a pagar; se crítica impedir, excluir só nesse caso. Anulação não gera lançamento contábil.
- No novo ano, origens antigas precisam de **vínculo a recurso válido** (em lote, pelo De x Para de recursos, ou individual). Ativar "Habilitar o gerenciamento de origem". **Sem vínculo não liquida/paga restos nem cadastra/paga despesas extras.** Depois clicar + para reconhecer como despesa extra a pagar.
- Boas práticas: anular no último dia útil; cadastrar despesa extra só quando for baixar; agrupar retenções em Origens a pagar.

## Encerramento financeiro
- Executando > Período financeiro > Encerrar: 31/12 + motivo; opcional anular estimativos com saldo. Sem documentos não escriturados/inconsistentes e sem validação com Erro em 31/12. Conferir com relatório **Checklist do Ranking STN**.

## Encerramento contábil
- Escriturando > Períodos > Encerrar período (31/12): **Executar as validações**, **Encerrar exercício**, **Executar as fases** (obrigatórias); **Gerar número de controle** só SC e PR. Acompanhar em Mais detalhes/Histórico; pode demorar.
- Situação Não escriturado/Inconsistente após encerrar → resquício de base → suporte Betha.

## Início financeiro
- Executando > Período financeiro > seta > Iniciar exercício; **marcar todas as opções** (saldos iniciais, ativações, cópias). Movimento posterior no ano anterior → **reexecutar**. Restos, despesas extras, saldos bancários e consignações são levados automaticamente.

## Desativar (engrenagem > Desativar) antes do início contábil
- Deduções de receita, Receitas extraorçamentárias, Origens de alteração da despesa e da receita, Tipos de aplicação, Tipos de bloqueio, Transações financeiras, Retenções.

## Início contábil
- Escriturando > Períodos > Iniciar exercício: marcar todas; **01/01 nos dois campos**; Sim. Conferir saldos iniciais e aberturas em Escriturações de documentos.
- Não escriturado/Inconsistente: saldo da conta ≠ saldo da conta corrente → analisar saldo no ano anterior e preencher a conta corrente; persistindo, suporte.

## Erros comuns
| Situação | Causa | Solução |
|---|---|---|
| Não encerra o exercício | Documentos não escriturados/inconsistentes | Corrigir e revalidar |
| Validação com Erro em 31/12 | Pendência cadastral/contábil | Ajustar e revalidar |
| Anulação de despesa extra bloqueada | Crítica de usuário | Excluir (só nesse caso) |
| Não liquida/paga restos | Origem sem recurso válido | Vincular recurso do novo ano |
| Saldos iniciais desatualizados | Movimento após o início | Reexecutar Iniciar exercício |
