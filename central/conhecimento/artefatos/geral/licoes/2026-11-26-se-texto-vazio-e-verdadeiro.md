---
data: '2026-11-26'
sistema: _geral
status: validada
origem: 2026-11-26-porto-real-fornecedor-empenho
tags: [bfc, se, parametro-opcional, validacao]
---

# Em BFC, `se (texto)` é verdadeiro para texto vazio

**Erro:** com `unidade = parametros.unidade.valor ?: ""` e o parâmetro em branco, o bloco `se (unidade) { ... suspender(...) }` executou e a fonte parou com "O parâmetro Unidade deve ter exatamente 5 números".

**Causa:** o comando `se` da BFC não segue a regra do Groovy, em que `""` vale falso. Ele trata qualquer valor não nulo como verdadeiro.

**Correção:** use o padrão dos exemplos validados:

```groovy
se (unidade ?: falso) { ... }
```

O operador ternário do Groovy (`cond ? a : b`) segue a regra normal e funciona com `""`.

Visto também em: 2026-12-02-pinheiral-iptu-taxas-por-imovel. **Vale também para lista vazia:** com `ids = []`, `se (ids) { ... }` entrou no bloco e o critério ficou `id in ()` (erro de sintaxe). Teste `ids.size() > 0` ou `!= null` explicitamente.

Visto também em: 2026-12-03-porto-real-bloqueios-desbloqueios. Com as listas múltiplas em branco (`parametros.p_x?.selecionados?.valor ?: []`), `se (p_despesa)` montou `despesa.numero in ()` e a fonte parou com "Parser error". Padrão que funcionou para lista múltipla opcional:

```groovy
p_despesa = (parametros.p_despesa?.selecionados?.valor ?: []).findAll{ it != null && "${it}" != "" }
se (p_despesa.size() > 0) { c += " and bloqueio.despesa.numero in (${p_despesa.join(',')})" }
```
