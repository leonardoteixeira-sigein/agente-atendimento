---
data: '2026-12-04'
sistema: _geral
status: validada
origem: 2026-12-03-porto-real-bloqueios-desbloqueios
tags: [bfc, groovy, gstring, map, lista, contains]
---

# Texto com `${...}` não casa em `contains` nem em chave de mapa: use `.toString()`

**Erro:** "A propriedade 'key' não é acessível em um elemento nulo" (numa linha que pegava `porRec.entrySet().sort{...}[0].key`). O mapa estava vazio porque `desps.contains(it.desp)` nunca era verdadeiro.

**Causa:** `"${x}"` é um texto interpolado (GString), e não um texto comum. A lista `desps` saiu das chaves de um mapa, enquanto `it.desp` era o GString guardado na lista. Um GString e um texto comum com o mesmo conteúdo não são iguais para `contains`, `==` entre coleções e chaves de mapa. O mesmo vale para comparar `"${a}" == textoDeOutraFonte`.

**Correção (validada na conferência):** converta na hora de montar o valor e ordene as chaves em vez de usar `entrySet()`:

```groovy
dn = "${b.bloqueio.despesa?.numero}".toString()
desps = porDesp.keySet().toList().sort{ -porDesp[it] }.take(2)
se ("${d.recurso?.numero}".toString() == rec) { ... }
```

`.toString()` funciona no script e na fonte. No **filtro avançado** de parâmetro, ele não existe (ver `2026-11-27-lista-dependente-de-outro-parametro.md`).
