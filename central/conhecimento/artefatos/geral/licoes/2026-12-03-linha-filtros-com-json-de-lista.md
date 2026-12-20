---
data: '2026-12-03'
sistema: _geral
status: validada
origem: 2026-12-03-porto-real-bloqueios-desbloqueios
tags: [jrxml, parametro, lista, cabecalho, RELATORIO_PARAMETROS]
---

# A linha "Filtros" mostra listas como JSON: limpe no jrxml

**Descoberta:** com um parâmetro de lista dinâmica preenchido, o `$P{RELATORIO_PARAMETROS}` que a plataforma monta trouxe `Natureza da despesa (começa com): [{"valor":"33903900000000","descricao":"3.3.90.39.00.00.00.00 / OUTROS SERVIÇOS ..."}]`. Exercício, datas e listas estáticas aparecem normais.

**Correção (validada no PDF):** no textField da linha "Filtros" do modelo, deixe só a descrição:

```java
$P{RELATORIO_PARAMETROS}.replaceAll("\\{\"valor\":[^,]*,\"descricao\":\"([^\"]*)\"\\}", "$1").replaceAll("\\[([^\\[\\]]*)\\]", "$1")
```

Atenção ao gerar o jrxml por script: as barras precisam chegar **duplas** no arquivo (`\{`). Um heredoc com `python -` no Bash do Windows perdeu metade delas; gere o texto com `chr(92)` ou pela ferramenta de escrever arquivo e confira com `repr`.
