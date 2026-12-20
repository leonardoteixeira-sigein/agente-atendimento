---
data: '2026-12-04'
sistema: _geral
status: nao_validada
origem: 2026-12-03-porto-real-bloqueios-desbloqueios
tags: [parametro, lista, indefinida, filtro, relatorio, script]
---

# Lista múltipla indefinida: o usuário digita os valores, e o script lê `.valor`, não `.selecionados`

**Descoberta:** para deixar o usuário digitar números livres (natureza da despesa sem máscara, `339030`), o padrão usado no "Balancete da Despesa - RJ" é o parâmetro do relatório como **Lista múltipla**, com "Opções da lista" **Indefinida**. Não há fonte nem campo "Filtro". O usuário digita cada valor e tecla Enter. A dica do Balancete explica o coringa: "utilizar ? (interrogação) como caracter coringa ... Ex.: para filtrar pelo segundo nível da natureza sendo 01, utilizar ??01". No script, cada `?` vira `_` do `like`.

**Erro:** o agente copiou a leitura do Balancete, `parametros.p_natureza?.selecionados?.valor`, e declarou o parâmetro do script também como Lista múltipla indefinida. A natureza chegava vazia, e o filtro não era aplicado.

**Causa / correção (feita pelo técnico):** na lista indefinida, os valores digitados não vêm em `.selecionados`. O técnico deixou o parâmetro do **script** como **Caracter (Indefinida)**, com o do relatório ainda Lista múltipla indefinida e o mesmo mapeamento na FONTE DINÂMICA, e leu `.valor`:

```groovy
p_natureza = (parametros.p_natureza?.valor ?: []).join(',').collect{ "${it}".substituir("?","_").expressao(~/[^0-9_]/).substituirPor("") }.findAll{ it.size() > 0 }
se (p_natureza.size() > 0) { c += " and (" + p_natureza.collect{ "bloqueio.despesa.natureza.numero like '${it}%'" }.join(' or ') + ")" }
```

O técnico confirmou o filtro funcionando. Não houve rodada de totais (por isso `nao_validada`).

**Atenção (não verificado):** se `.valor` chegar como texto (`"339030,3190"`), um `.collect` sobre texto percorre caractere por caractere. Ao reaproveitar, confira com uma natureza que não comece igual às outras (ex.: `339039` não pode trazer `319011`). Se trouxer, separe antes: `"${parametros.p_natureza?.valor ?: ''}".tokenize(',')`.

Diferença em relação à lista dinâmica da demanda de 2026-12-03: lá o valor era o número completo (`33903900000000`) e a fonte tirava os níveis zerados pela máscara. Na lista indefinida não há máscara, e o valor digitado já é o prefixo.
