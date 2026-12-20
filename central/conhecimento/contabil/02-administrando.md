# Contábil Cloud — Menu Administrando
Fonte: https://contabil.ajuda.betha.cloud/contabil-cloud/ajuda/Administrando

## Funcional programática (compartilhada com Planejamento Cloud)
- **Programas**: Período só com Horizonte "Temporário". Excluir só sem relacionamentos.
- **Configuração de funcionais**: funções/subfunções da Portaria MOG 42/1999 já carregadas; reutilizar marcando **Em uso**. Engrenagem: Usar este, Editar, Excluir, Duplicar, Relacionamento de funcionais.
  - "Usar este" só se não houver registros em configurações anteriores. **Não altera configuração em uso se LOA/LDO estiver Enviada ao legislativo ou Sancionada.**
  - **De x Para**: relaciona função/subfunção antiga ↔ nova (Sugerir só admin/técnico). Erro: "Já existe de-para realizado para configuração de funcionais".
  - Subfunção só com configuração selecionada.
- **Ações**: Atividade (2,4,6,8), Projeto (1,3,5,7), Operação especial (0); Tipo preenchido pelo número. Inclusão/alteração só com peça "Em elaboração" ou "Em alteração". Outras opções > Criar próxima ação.

## Pessoas (compartilhado com Tesouraria; no Compras = Fornecedores)
- **Assinantes**: exigem Grupo de configuração de assinaturas.
- **Credores** PF/PJ: abas Informações gerais, Dados pessoais, Documentos (PF), Contas bancárias (exige **agência cadastrada**; estrela = favorita sugerida no pagamento), **EFD‑REINF**, Campos adicionais.
  - Reinf: produtor rural → contribuição sobre folha; PJ → cessão de mão de obra/empreitada; com **CPRB** a retenção cai de 11% para 3,5%; Natureza de rendimentos.
  - Desativar: "Registro desativado" + data. Cadastro rápido pelo empenho.
- **Ordenadores da despesa**: + Ordenador > + Organograma > + Período. Data final exige **Motivo da baixa**.
- **Responsáveis**: cadastrar antes Tipos de responsáveis; períodos; inativa pela data.

## Assinaturas
- + Assinatura > Grupo > + Assinante (ordem pelo número). Não permite dois registros com o mesmo grupo. Na emissão: campo Assinatura (rodapé) e "Enviar relatório para solicitação de assinatura(s)" (No Paper).

## Atos
- Ordem: Tipos de atos → Naturezas de texto jurídico → Fontes de divulgação → Atos.
- Ato é unificado (Contábil, Planejamento, Compras); usado em sanção de PPA/LDO/LOA, alterações orçamentárias, diárias.
- Data de publicação preenchida → Data a vigorar e Fonte(s) obrigatórias. Anexos exigidos em algumas prestações ao TCE.

## Erros comuns
- De‑para existente bloqueia troca de configuração de funcionais.
- LOA/LDO enviada/sancionada bloqueia alteração de funcionais e ações.
- Conta bancária do credor não salva → cadastrar agência antes.
- Ordenador com data final sem motivo; ato publicado sem fonte; assinatura com grupo repetido.

## Estrutura organizacional
- **Organogramas**: Criar configuração (descrição, níveis, dígitos, separador); níveis 1 Órgão e 2 Unidade automáticos; **máx. 6 níveis**. Engrenagem: Usar este, Editar, Duplicar (mudar descrição), Excluir. **Reutilizar a do ano anterior**; mudança estrutural (ex.: extinção de fundo) → duplicar e ajustar.
- **Entidades**: Nome, CNPJ, Município, Esfera e Fuso não editáveis. Brasão clicando na imagem. Campos adicionais (ex.: Código TCE). Natureza jurídica Consórcio libera Contratos de rateio.

## Naturezas (Administrando > Naturezas, abas Receitas/Despesas)
- Receita: código de 8 dígitos; editar/excluir só sem registros/arrecadações; Marcadores (SIOPS); Desdobrar só sintética.
- Despesa: c.g.mm.ee.dd — categoria (3 corrente, 4 capital), grupo (1–6), modalidade (20, 30, 40, 90, 99…), elemento (14 Diárias‑Civil, 30 Material de consumo, 52 Equipamentos…), desdobramento facultativo.
- Institucional até 5 dígitos; Funcional 5 (função 2 + subfunção 3).

## Controle
- **Localizadores**: localização dos beneficiários; após vínculo com despesa e LOA sancionada não cria novos.
- **Recursos** (fontes/destinações): mesmo código na receita e despesa. Opção "Enumerar de forma distinta os recursos de superávit financeiro" (TCE‑SC); não altera após uso. Mais opções: Ato, Dívida, Convênio, Contrato (aparecem no empenho), **Emenda**.
- **Retenções** (IPC 11 STN): Orçamentária → Receita + Credores + Obrigações fiscais (Reinf) + Contas contábeis; Extraorçamentária → Recurso administrador (ex.: PR). **Com movimento não altera Tipo nem Pagamento antecipado.** Engrenagem: Copiar, **Ativar retenção** (para usar no novo exercício; a Betha já ativa no início do exercício).
- **Receitas extraorçamentárias**: não contemplam retenções (essas geram Despesas extras). Ativar no início do exercício.
- **Comprovantes**: NF, guias, CT‑e, extratos — usados em adiantamentos, liquidação, despesa extra e Contratos. Classificação: Compras e serviços (bruto, desconto, líquido, vencimentos, retenções, anexos) ou Prestação de contas (valor e anexos).
- **Diárias**: elemento 14; valor unitário automático se informada a Natureza de diária.
- **Emendas parlamentares** (Controle > Emendas): Número idêntico ao do TCE; Esfera; Modalidade (Individual, Bancada, Comissão, Relator). **Emenda pix** obrigatória para Estadual/Federal Individual; Grupo parlamentar para Comissão/Bancada; Responsável para Individual/Relator; Plano de trabalho obrigatório para Municipal. Anexos até 25 MB.
  - Vínculo (ADPF 854 STF / TCE‑SC): Federal/Estadual → no **Recurso**; Municipal → na **Despesa** da LOA ou na alteração orçamentária. Lançamentos já feitos: F4 script "Enviar Escrituração da LOA" e reescrituração em lote (Escriturar > Apenas contas contábeis, classes 1, 3 e 7).

## Bancários
- **Agências**: cadastrar antes da conta (bancos do BACEN).
- **Contas**: Banco primeiro; tipo Corrente/Aplicação/Salário (pode mais de um); Responsáveis, Vigência, Marcadores, Anexos. **Recursos movimentados** restringe recursos (crítica). **Recursos administrados** confronta saldo bancário × recurso (TCE‑PR; relatório DFRs – Demonstrativo dos Saldos da Administração de Recursos). Recurso padrão (estrela) sugerido em aplicação, resgate, depósito, saque, ajuste, saldo inicial, transferências.

## Cadastros auxiliares
- Projeções atuariais (Portaria MPS 403/2008, 75 anos) — plano previdenciário e financeiro.
- Unidades de medida; Origens de alterações de despesa (ativar por exercício); Tipos de comprovante.
- **Deduções da receita** (MCASP): transferências constitucionais, restituições (excedente/exercícios anteriores → despesa), convênios, renúncia (LRF art. 14). **Ativar no exercício** para aparecer nas receitas.
- Tipos de dívidas (Interno/Externo), Tipos de precatórios (EC 62/2009), Tipos de responsáveis, Tipos de administração, Tipos de alteração de receita, **Transações financeiras** (compartilhado com Tesouraria), Tipos de bloqueio, Tipos de aplicações (Tesouraria) — vários exigem **ativação por exercício**.
- **Despesas não previstas na LOA**: para suplementar via alteração orçamentária (dependem de organograma, programa, ação, função/subfunção, localizador, natureza).
- **Receitas não previstas na LOA**: arrecadação só com saldo (reestimar via alteração orçamentária).
- **Desmembramento de receitas**: pré-configura recursos e deduções da receita. Ordem: Naturezas → Receitas não previstas → Desmembramento → Arrecadação/Alteração.
- **Saldo inicial extraorçamentário**: saldos de retenções/receitas extra na implantação (também via API).
- **Solicitações de despesas**: tipo "Solicitar alteração orçamentária" ou "Inclusão/alteração na LOA em elaboração" (Tramitar > Enviar para LOA → widget de Despesas da LOA no Planejamento). Número até 9 dígitos, sem duplicar. Edição só "Em andamento". **Devolução é feita no Planejamento Cloud.**
