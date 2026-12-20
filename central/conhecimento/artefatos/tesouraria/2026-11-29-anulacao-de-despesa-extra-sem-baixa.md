---
data: '2026-11-29'
sistema: tesouraria
status: validada
origem: 2026-11-29-itatiaia-pagamentos-por-documento
tags: [despesa-extra, anulacao, baixa, pagamento]
---

# Anulação de despesa extra sem baixa é cancelamento, não anulação de pagamento

**Descoberta:** em `Dados.contabilidade.v1.anulacoes.despesasExtras`, quase todas as anulações de um ano (320 de 335 no teste) eram de despesas extras **que nunca tiveram baixa**:
- `baixa.data` vazia (vem com ano 1800);
- `paga = false`;
- anulação igual ao valor inteiro da despesa.

Isso é o cancelamento da despesa extra antes de pagar (por exemplo, uma retenção estornada), não o estorno de um pagamento.

**Erro que isso causaria:** um relatório de pagamentos que acrescenta uma linha para "anulação no período de pagamento de fora do período" criava 320 linhas com data 01/01/1800 e tirava do líquido um valor que nunca foi pago.

**Correção:** só conte a anulação de despesa extra como anulação de pagamento quando a despesa tem baixa válida. Para a linha "só de anulação", a baixa também precisa ser anterior ao período.

```groovy
dataValida = { dt -> dt != nulo && Datas.ano(dt) != 1800 }
percorrer (Dados.contabilidade.v1.despesasExtras.busca(criterio: "id in (${lote.join(', ')})", campos: "id, valor, baixa(data, numeroDocumento)")) { d ->
  se (dataValida(d.baixa?.data) && d.baixa.data.formatar("yyyy-MM-dd") < ini) {
    // linha com bruto 0 e o valor anulado
  }
}
```

A anulação de pagamento de empenho (`anulacoes.pagamentosEmpenhos`) não tem esse caso: sempre aponta para um pagamento com data.
