# SIOPE e SIOPS
Fontes: .../contabil-cloud/prestacao-de-contas/siope e .../siops

## SIOPE (educação)
- Desde a Portaria 710/2021 a geração é por **fonte de recursos** (exceto **SP**, que usa marcadores; AM cita marcadores). Marcadores mantidos: Creche, Pré‑escola, Transporte escolar.
- Deduções: tipo **FUNDEB** → coluna "Deduções FUNDEB"; demais → "Outras deduções" (Administrando > Cadastros auxiliares > Deduções da receita).
- Fontes (2023+): X.500 MDE impostos (CO 1001); X.540 FUNDEB 70% (CO 1070); X.550 salário‑educação; X.570 convênios federais. FUNDEB com quadros VAAF, VAAT, VAAR.
- Geração: script **"Prestação de Contas SIOPE – 20XX"** (F4 > Scripts ou Utilitários > Gerenciador de scripts). Matrículas preenchidas por consulta ao SIOPE (cadastro SIOPE na lupa; conferir em Relatórios > Matrículas).
- Importar no programa SIOPE: Arquivo > Importar dados de arquivo CSV (todos ou item selecionado).
- Despesas: Função 12, subfunção, exclui modalidades 71, 73, 74, 91; matrículas rateiam subfunções gerais (122, 306).
- Atenção: "Quadro consolidado de receitas" não considera 1.3.2.1.00.1 (remuneração de depósitos), mas o SIOPE inclui.

## SIOPS (saúde, bimestral)
- Pré-requisitos: programa SIOPS; configurar **Componentes padrão**, **Marcadores** e **Fontes** (empenhos, receitas, despesas, recursos); campo adicional "Natureza do SIOPS" nas naturezas de receita (se não existir).
- Geração: Utilitários > Gerenciador de scripts > **"[SIOPS – 20XX] – Gerar arquivo"** (exercício, bimestre, grupo: todos ou receitas/despesas/disponibilidade/RP/limites/RP cancelados/COVID; "Depurar geração" só para suporte).
- Importar: SIOPS > Dados > Importar > Integração com terceiros. Completar manualmente Dados gerais e Informações adicionais (Conselho, Fundo).
- Por fonte desde 2023 (exceto SP): X.500, X.501, X.600–X.635. Componente federal com De x Para pronto (SC: componentes estaduais Betha). Marcadores complementam (limite não cumprido, RP cancelados, PSF/PACS, COVID‑19).
- Despesas: só função 10, consolidando adm. direta e indireta.
