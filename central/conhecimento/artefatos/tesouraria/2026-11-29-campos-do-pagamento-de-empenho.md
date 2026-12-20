---
data: '2026-11-29'
sistema: tesouraria
status: validada
origem: 2026-11-29-itatiaia-pagamentos-por-documento
tags: [pagamento, empenho, campos, comprovante, recurso]
---

# Pagamento de empenho: o valor é `valorTotalPagamento`, e a baixa não tem data

**Erro:** `Dados.contabilidade.v1.pagamentosEmpenhos.busca(campos: "id, valor, ...")` → "O campo 'valor' não existe em 'Pagamento'".

**Campos certos** (tipo `Pagamento`, conferidos nos metadados e numa execução "Concluído"):
- `id`, `data`, `numeroCadastro.numero`, `exercicio.ano`, `entidade.id`, `restoPagar`;
- `valorTotalPagamento`, `valorTotalRetencao`;
- `empenho(...)`, `subempenho(numero)`: `subempenho.numero` vem 0 quando não é subempenho;
- `baixa(numeroDocumento, valor, contaBancariaEntidade, contaBancariaCredor, transacaoFinanceiraExercicio)`. **A baixa do pagamento não tem `data`**: a data é a do pagamento. A baixa da despesa extra tem `baixa.data`.

**Conferido em 2025** (todas as entidades do banco):
- `valorTotalPagamento` = soma de `baixa.valor` = soma de `pagamentosVinculosLiquidacoes.valor`;
- cada pagamento tinha uma única liquidação e um único recurso.

**Temas usados com sucesso na mesma fonte:**
- `recursos.pagamentos`: `pagamento(id)`, `recursoVinculo(recurso(numero, descricao))`;
- `comprovantesLiquidacoes`: `liquidacao(id)`, `comprovanteVinculo(comprovante(numero, serie, tipo(descricao)))`. Só cerca de 1/3 das liquidações pagas tinham comprovante;
- `anulacoes.pagamentosEmpenhos`: `anulacao(valor, data)`, `pagamento(id)`, `valorAnulacaoBaixa`. A soma de `anulacao.valor` foi igual à de `valorAnulacaoBaixa`;
- `recursos.despesasExtras` e `comprovantes.despesasExtras`: filtro `despesaExtra.id in (...)`;
- `anulacoes.despesasExtras`: `anulacao(valor, data)`, `despesaExtra(id)`; filtro `anulacao.data` e `anulacao.entidade.id`.

Para buscar em lotes, use `id in (...)` com até 200 ids. Rodou em menos de 1 min para 15 mil pagamentos.
