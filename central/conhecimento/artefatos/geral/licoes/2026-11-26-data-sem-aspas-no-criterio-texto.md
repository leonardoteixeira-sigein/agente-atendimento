---
data: '2026-11-26'
sistema: _geral
status: validada
origem: 2026-11-26-porto-real-fornecedor-empenho
tags: [criterio, data, busca, erro-interno]
---

# Critério em texto: datas sem aspas

**Erro:** `busca(criterio: "... and dataAquisicao >= '2025-01-01' ...")` → "Erro ao executar leitura dos dados da fonte patrimonio.v1.bens.busca, motivo: Erro interno do servidor."

**Correção:** no critério em **texto**, a data `yyyy-MM-dd` vai **sem aspas**, como em `exemplos/patrimonio/entradas-por-docfiscal`:

```groovy
dataIni = parametros.dataAquiIni.valor.formatar("yyyy-MM-dd")
criterio = "entidade.id = $entidade and dataAquisicao >= $dataIni and dataAquisicao <= $dataFim"
```

Com o construtor `Criterio.onde(...)`, a regra é outra: o exemplo de Porto Real usa `[delimitador: "'"]`. Não misture os dois estilos.

**Pista:** "Erro interno do servidor" na `busca` costuma ser critério ou campo inválido, não falha da plataforma. Compare com um exemplo que funcionou antes de tentar de novo.
