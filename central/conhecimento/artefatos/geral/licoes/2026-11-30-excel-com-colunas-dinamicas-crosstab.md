---
data: '2026-11-30'
sistema: _geral
status: validada
origem: 2026-11-30-resende-descompressao-salarial
tags: [jrxml, crosstab, excel, xlsx, exportacao, colunas-dinamicas]
---

# Relatório em Excel com uma coluna por item variável (crosstab + XLSX)

**Descoberta:** quando o pedido é "uma linha por X e uma coluna por cada Y que existir" (ex.: um servidor por linha e um evento por coluna), funciona assim:
- a fonte devolve uma linha por **X × Y** (formato longo);
- o .jrxml tem um **crosstab** no `<summary>`;
- a execução sai em **XLSX**.

**Como usar:**
- **Fonte:** colunas fixas de X + `evento` (texto ordenável, ex.: código com zeros à esquerda + " - " + descrição) + `valor`. Para ordenar as linhas pelo número, mande também uma chave `ordem` com zeros à esquerda.
- **Crosstab:**
  - o primeiro `rowGroup` é a chave `ordem` (`width="0"`, `totalPosition="End"`, para a linha TOTAL GERAL);
  - depois vem um `rowGroup` por coluna fixa (matrícula, nome, data...), cada um com `totalPosition` padrão (None);
  - um `columnGroup` por `evento` com `totalPosition="End"` (coluna TOTAL), medida `Sum` de `valor` e as 4 `crosstabCell` (normal, total de coluna, total de linha, total geral);
  - os rótulos das colunas fixas ficam no `crosstabHeaderCell`;
  - a largura do `crosstabTotalRowHeader` do primeiro grupo é a soma das larguras dos grupos de linha.
- **Página:** `isIgnorePagination="true"` e `pageWidth` grande (ex.: 14000), para o crosstab não quebrar colunas em páginas. Propriedades `net.sf.jasperreports.export.xls.detect.cell.type=true` e `...remove.empty.space.between.rows/columns=true`.
- **Executar em Excel:** no diálogo de execução, **OPÇÕES → Opções de exportação → XLSX**. Formatos disponíveis: PDF, HTML, TXT, XML, CSV, XLS, XLSX, ODS, DOC, DOCX, ODT.
- **Seção `<detail>`:** precisa existir, mesmo vazia (`2026-11-30-jrxml-exige-secao-detail.md`).

**Resultado visto:** uma planilha com o cabeçalho numa linha, uma linha por servidor e 121 colunas de evento + TOTAL. As datas e os valores saem como tipos do Excel (data e número). As células sem valor saem 0. Para 6 mil linhas × 121 colunas, a execução levou cerca de 1 min.

**Visto também (ajuste 2 da mesma demanda): evitar células mescladas no Excel**
- **Grupos de linha aninhados mesclam células verticalmente.** Com os grupos matrícula > competência, a célula da matrícula ocupa as linhas de todas as competências e, no Excel, as linhas de baixo ficam sem matrícula, o que quebra filtro e ordenação. Correção: **um único `rowGroup`** com uma chave única por linha, que traz as colunas fixas juntas (`ordenação|matrícula|competência|nome|...`, montada na fonte). No cabeçalho da linha, um `textField` por coluna com `$V{grpOrdem}.split("\|", -1)[i]`; no XML a expressão fica `split("\|", -1)`. Para a data voltar a ser data no Excel: `new java.text.SimpleDateFormat("dd/MM/yyyy").parse(...)` com `pattern="dd/MM/yyyy"`.
- **Toda borda de elemento vira coluna no Excel.** Um campo de título com 900 px, cuja borda cai no meio de uma coluna de evento, fez o Excel mesclar duas colunas em todas as 12 mil linhas. Deixe a largura dos campos fora do crosstab igual a uma borda que já existe, por exemplo a largura das colunas fixas.
- Conferir no arquivo: `openpyxl` → `ws.merged_cells.ranges`; o normal é sobrar só o título e o rótulo de total.
- Na fonte, escreva texto que vai entrar na chave sem o separador: `.replace('|', '/')`.
