# Contábil Cloud — Visão geral
Fonte: https://contabil.ajuda.betha.cloud/contabil-cloud/ajuda/visao-geral

## Estrutura
- Acesso por usuário/senha da **Central do Usuário**. Menus: **Configurando**, **Administrando**, **Executando**, **Escriturando**.
- **Escrituração independe da execução**: inconsistências na escrituração não bloqueiam a execução orçamentária.
- Engrenagem **Utilitários**: relatórios customizados (Gerenciador de relatórios), Gerenciador de acessos, scripts, Campos adicionais, Calendário de exigências legais, Acessos por organograma.
- Tela inicial: Visão geral (atalhos); **Solicitações de atendimento** (chat, abrir chamado em Serviços Betha, respostas pendentes); ícone Wi‑Fi (conexão); **lupa** = Pesquisa rápida (abas Recursos, Relatórios, Scripts → "Gerenciando cadastros auxiliares").
- Padrão de cadastro: + [item] → obrigatórios (*) → Salvar / Salvar e adicionar novo; lápis edita; lixeira exclui (aviso com **Desfazer**); Pesquisar ou funil.

## Cadastros auxiliares (lupa > Recursos)
- **Cartões corporativos**: credor só pessoa física; número até 30 caracteres; vínculo automático Adiantamento/Diária (padrão Não). Credor não pode repetir; um credor não pode ter dois cartões com vínculo automático "Sim"; cartão precisa estar no mesmo database/entidade do pagamento.
- **Classificações contábeis** (técnico): Contas, Natureza da despesa, Natureza da receita — usadas por relatórios, eventos, críticas, jobs, integrações; alterações disparam script.
- **Deduções e Reembolsos (EFD‑Reinf)**: Previdência (oficial/privada), Pensão/Dependentes, Plano de saúde (nome + CNPJ da operadora), Desconto simplificado mensal (20%). Nº de dependentes vai no Credor. Comuns a todas as entidades do município.
- **Grupos de configuração de assinaturas** (assinante aceita/recusa; Ferramenta de Assinaturas).
- **Lotes de validações**: só para "Escrituração: Encerramento de período". Predecessora: números e vírgulas, sem duplicar, menores que a Sequência. Alerta marcado = crítica Alerta; desmarcado = Erro.
- **Marcadores**: padrão (Fundeb 40%, COVID‑19, SIOPE, SIOPS) e customizados — Empenhos, Recursos, Despesas.
- **Naturezas de diárias**: atos e valores; diárias no elemento **14 (Diárias – Civil)**.
- **SIOPE**: matrículas por tipo de ensino (cada tipo uma vez, ≥ 1 público: indígenas, quilombolas, do campo, privados de liberdade). Envio pelo script "Prestação de Contas SIOPE – 202X".
- **Superávit financeiro por recursos**: limites por conta/organograma; só recursos marcados como superávit (Administrando > Controle > Recursos).
- **Áreas de atuação**: descrição única.

## Calendário de exigências legais (Utilitários)
- Filtros: período, área (padrão Contabilidade), abrangência, UF. Cores: ≤ 7 dias vermelho; ≤ 30 amarelo; > 60 azul. Ícone i: limite legal, tipo de envio, dicas.

## Acessos por organograma (Utilitários)
- Abas Usuários / Grupos. Permissão vale só para os organogramas informados (sintético não estende aos filhos). **Organograma novo exige concessão manual.** Admin vê todos. Vale para toda a linha contábil (Contábil, Planejamento…).
