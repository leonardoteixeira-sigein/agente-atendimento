---
data: '2026-11-27'
sistema: _geral
status: validada
origem: 2026-11-27-itatiaia-saldo-por-contrato
tags: [bfc, sintaxe, se, senao, closure]
---

# `senao` precisa de chaves e na mesma linha do `}`; `it` não atravessa o bloco `se`

**Erros e correções:**

1. `senao se (x) { ... }` → compilação: "A instrução senao deve ter um corpo." Não existe `senao se`. Use `senao { se (x) { ... } }` ou vários `se` independentes.
2. `senao` numa linha nova, depois do `}` do `se` → execução: "O bloco 'senao' está sendo chamado sem o 'se' ou está sendo declarado mais de uma vez." Escreva `} senao {` na mesma linha.
3. Dentro de `lista.each { ... se (...) { it.campo } }`, o `it` dentro do bloco `se` não é o item do `each`. Deu "A propriedade 'contratacao' não é acessível em um elemento nulo". Dê nome ao parâmetro: `lista.each { ad -> se (...) { ad.campo } }`.

```groovy
busca(...).each { ad ->
  se (ok) { total += ad.valor } senao { outros += ad.valor }
}
```
