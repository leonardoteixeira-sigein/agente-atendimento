---
data: '2026-11-26'
sistema: _geral
status: validada
origem: 2026-11-26-porto-real-fornecedor-empenho
tags: [conferencia, suspender, depuracao, script]
---

# Ler valores de um script sem log: `suspender`

Na entidade Custom não há log de execução para scripts publicados. Para ler um número calculado (conferência ou depuração), termine o script com:

```groovy
suspender("CONFERENCIA bens=${n} total=${t}")
```

A execução aparece como ⚠ ERRO, e a mensagem do ERRO traz o texto: "Falha na execução do Script ... Detalhes: CONFERENCIA bens=385 total=421315.86". Use um script do tipo **Script** (não fonte dinâmica), sem parâmetros e com os filtros fixos no código, reescrito a cada demanda.

**Limite de tamanho (visto também em: 2026-11-27-itatiaia-saldo-por-contrato):** a mensagem volta cortada no meio quando passa de uns 930 caracteres (o Studio mostra o começo, "..." e o fim). Mande só totais e contagens, arredonde com `Numeros.arredonda(v, 2)` e quebre a conferência em rodadas curtas.

Visto também em: 2026-12-02-pinheiral-iptu-taxas-por-imovel (mensagem de sondagem cortada no meio; a conferência por receita coube em uma linha com ~600 caracteres).
