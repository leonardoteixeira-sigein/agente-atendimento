---
data: '2026-11-27'
sistema: _geral
status: validada
origem: 2026-11-27-porto-real-balancete-por-almoxarifado
tags: [parametro, lista-dinamica, studio, dialogo]
---

# Colunas da fonte presas no parâmetro seguinte ("Salvar e adicionar novo")

**Erro:** depois de salvar um parâmetro de lista dinâmica (ex.: Entidade, fonte "Listagem de entidades da Suíte") com **SALVAR E ADICIONAR NOVO**, o parâmetro seguinte, com outra fonte ("Listagem dos almoxarifados"), continuou oferecendo em Valor/Descrição as colunas da fonte anterior (`cnpj`, `nome`, `cnae.descricao`...). Trocar a fonte de novo não atualizou a lista.

**Correção:** CANCELAR o parâmetro e criá-lo pelo botão **+ PARÂMETRO** do diálogo "Definindo parâmetros". Aí as colunas da fonte nova aparecem (`descricao (opcional)`, `id (opcional)`...).

**Regra prática:** depois de uma lista dinâmica, crie o próximo parâmetro de lista dinâmica pelo + PARÂMETRO. Confira a lista de colunas antes de escolher: se vier coluna que não é da fonte, recomece o parâmetro.

**Visto também em 2026-11-27-itatiaia-economicidade-licitacoes:** com **lista estática** acontece o mesmo. Depois de salvar "Valor previsto" (opções HOMOLOGADOS/TOTAL) com SALVAR E ADICIONAR NOVO, o parâmetro seguinte, "Agrupar por modalidade", já abriu com essas duas opções na grade. Bastou sobrescrever cada célula (clique, Ctrl+A, digitar). O parâmetro anterior não foi alterado, como mostrou o link "(Opções)" na lista de parâmetros. Confira a grade antes de salvar.

**Visto também em 2026-11-29-itatiaia-pagamentos-por-documento:** a grade de opções estáticas também traz as **linhas** do parâmetro anterior. Ao criar "Exibir anulações" (2 opções) depois de "Agrupar por", apareceu uma terceira linha vazia. Ela foi removida pelo ícone da última coluna antes de salvar.
