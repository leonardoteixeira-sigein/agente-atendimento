---
data: '2026-12-02'
sistema: _geral
status: validada
origem: 2026-12-02-pinheiral-iptu-taxas-por-imovel
tags: [parametro, valor-padrao, ano, relatorio, fonte-dinamica]
---

# Parâmetro "exercício" com padrão no ano corrente

**Descoberta:** o campo "Valor padrão" do parâmetro (diálogo "Editando parâmetro") só aceita valor fixo. Não há exemplo de padrão dinâmico na base.

**Como fazer:**
1. No relatório (PARÂMETROS → lápis do parâmetro), mude **Obrigatório** para **Não** e escreva na dica "Deixe em branco para usar o ano corrente.".
2. Faça o mesmo no parâmetro da **fonte**. No editor do script, o botão só vira "Editar parâmetros" depois de clicar em "Editar o script"; antes ele é "Visualizar parâmetros". Se só o relatório for opcional, a fonte continua exigindo o valor.
3. Na fonte:

```groovy
pAno = parametros.p_ano?.valor
se (pAno == null) { pAno = Datas.ano(Datas.hoje()) }
```

Testado executando em branco e com o ano: os totais foram iguais. A linha "Filtros" do cabeçalho (`$P{RELATORIO_PARAMETROS}`) não mostra o ano quando ele vem em branco.
