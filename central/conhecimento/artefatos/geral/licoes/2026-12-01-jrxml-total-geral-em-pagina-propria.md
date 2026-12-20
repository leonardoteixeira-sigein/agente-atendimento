---
data: '2026-12-01'
sistema: _geral
status: validada
origem: 2026-12-01-pirai-vales-transporte-quebras
tags: [jrxml, summary, cabecalho, distinctcount]
---

# .jrxml: total geral numa página própria sem cabeçalho, e contagem de pessoas distintas

**Erro:** quando a `<summary>` cai numa página nova, a página sai sem o cabeçalho (brasão, título, parâmetros) e sem o rodapé (protocolo).

**Correção:** no `<jasperReport>`, use `isSummaryWithPageHeaderAndFooter="true"`.

**Contar pessoas, não linhas:** com uma linha por item (trajeto, evento) e várias por servidor, `Count` conta linhas. Para servidores, use `calculation="DistinctCount"` na matrícula, com `resetType="Group"` para o subtotal do grupo:

```xml
<variable name="servidoresEmpresa" class="java.lang.Integer" resetType="Group" resetGroup="Empresa" calculation="DistinctCount">
  <variableExpression><![CDATA[$F{matricula}]]></variableExpression>
</variable>
```
