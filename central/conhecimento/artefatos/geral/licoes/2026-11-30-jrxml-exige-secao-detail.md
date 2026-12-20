---
data: '2026-11-30'
sistema: _geral
status: validada
origem: 2026-11-30-resende-descompressao-salarial
tags: [jrxml, studio, upload, crosstab]
---

# O Studio recusa .jrxml sem a seção `<detail>`

**Erro:** ao salvar o arquivo no diálogo RELATÓRIO do editor, o Studio mostrou "É obrigatório existir no JRXML a seção Detail." e não aceitou o upload.

**Causa:** o layout punha tudo no `<summary>` (um crosstab) e não tinha `<detail>`. O JasperReports aceita isso, mas o Studio valida antes.

**Correção:** acrescentar uma seção de detalhe vazia, entre `<title>`/`<columnHeader>` e `<summary>`:

```xml
<detail>
	<band height="0" splitType="Stretch"/>
</detail>
```
