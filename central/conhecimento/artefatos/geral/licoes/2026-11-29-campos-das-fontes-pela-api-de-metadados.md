---
data: '2026-11-29'
sistema: _geral
status: validada
origem: 2026-11-29-itatiaia-pagamentos-por-documento
tags: [studio, fontes-de-dados, metadados, campos, api]
---

# Campos de qualquer fonte `Dados.*` pela API de metadados (sem abrir o explorador)

**Descoberta:** o painel "Explorar fontes de dados" do editor lê duas APIs. Com o `$http` da página (`angular.element(document.body).injector().get('$http')`), dá para ler as duas por JS, só com GET:

1. **Lista de fontes e temas do sistema:** `GET https://plataforma-dados.betha.cloud/dados/api/sistemas/@current/fontes/com-ativos`.
   - Devolve uma lista de fontes (`identificador`: `contabilidade`, `tesouraria`...).
   - Cada fonte traz `ativos[]` com `id`, `tema` (ex.: `comprovantesLiquidacoes`, `anulacoes.pagamentosEmpenhos`) e `nome` (`busca`).
2. **Campos de um tema:** `GET https://plataforma-dados.betha.cloud/dados/api/sistemas/@current/ativos/<id do ativo>/metadados`.
   - `representation.type` é o tipo da linha (ex.: `Pagamento`).
   - `types` traz **todos os campos de cada tipo**, com o tipo de cada um (ex.: `Pagamento: valorTotalPagamento: BigDecimal, baixa: BaixaPagamentoView`).
   - `expressions` traz só os caminhos **filtráveis** no critério (ex.: `anulacao.data`, `despesaExtra.baixa.numeroDocumento`). Campos de valor quase nunca aparecem aqui.

**Atenção:**
- O host `ctb-fontes-dados.betha.cloud` (o `enderecoMetadados` do ativo) dá erro de CORS pela página. Use o caminho `/metadados` da plataforma-dados.
- Um campo que não existe dá erro só na execução: "O campo 'valor' não existe em 'Pagamento'". Antes de escrever a fonte, olhe `types`.

```js
$http=angular.element(document.body).injector().get('$http')
f=(await $http.get('https://plataforma-dados.betha.cloud/dados/api/sistemas/@current/fontes/com-ativos')).data
a=f.find(x=>x.identificador=='contabilidade').ativos.find(x=>x.tema=='pagamentosEmpenhos'&&x.nome=='busca')
m=(await $http.get(`https://plataforma-dados.betha.cloud/dados/api/sistemas/@current/ativos/${a.id}/metadados`)).data
Object.entries(m.types.Pagamento).map(([k,v])=>k+':'+v.type)
```
