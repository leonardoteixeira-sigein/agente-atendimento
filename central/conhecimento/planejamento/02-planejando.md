# Planejamento Cloud — Planejando (PPA, LDO, LOA)
Fonte: https://contabil.ajuda.betha.cloud/planejamento-cloud/ajuda/Planejando

## PPA
- Quadriênio. Cadastro incremental (completo só exigido no envio/sanção). "+Criar novo PPA"; parâmetros em Configurando > Parâmetros > Planejamento (só alteráveis em elaboração).
- Configurações em uso: funcionais, naturezas de receita/despesa, recursos, organogramas.
- Receitas: só Natureza obrigatória; metas quadrienal/anuais, recursos (%), deduções, marcadores. Ícone de alerta = incompleto.
- Despesas: Programa e Ação obrigatórios; função, subfunção, natureza, valores, ≥ 1 recurso, **metas físicas** (produto, unidade, localizador, quantidade).
- Widgets Total planejado e Saldo dos recursos.
- **De x Para** de recursos/naturezas: converte só o que atende requisitos; natureza duplicada converte só a primeira.
- **Envio ao Legislativo**: data (Lei Orgânica); bloqueado se houver itens Em elaboração. Câmara reprovou → **Retornar ao Executivo**.
- **Sanção**: data, ato, observações. *Desfazer* (só após uma única sanção → Em elaboração); *Alterar PPA* (mudança legal; nova sanção gera histórico); *Editar a última sanção* (datas/atos); *Desfazer alterações* (volta ao último aprovado).

## LDO
- Parametrização em Configurando > Parâmetros > Planejamento > LDO; **não pode ser menos detalhada que o PPA**.
- Receitas: **Priorizar do PPA** (individual ou Adicionar todas) ou +Receita. Receita com dedução inativa no exercício não entra.
- Despesas: Priorizar do PPA (incompletas no PPA não são priorizadas) ou +Despesa; naturezas via +Natureza; metas físicas obrigatórias antes do envio.
- Transferências financeiras (+Destino), Cenários macroeconômicos (aplicados por script), **Limites** (+Limite, várias origens; sem duplicidade de classificação/tipo de crédito/entidade/organograma/origem; "Exclusão do limite" exige Limite correspondente; **bloqueio de créditos ocorre na LOA**).
- Expansão de despesas, Projeções atuariais, Resultados nominais, Riscos fiscais, Renúncias fiscais, **Metas fiscais** (programar os dois exercícios seguintes).
- Envio/sanção/alterações iguais ao PPA.

## LOA
- Classificação: institucional, funcional (2+3), programática (programa, ação, localizador), natureza c.g.mm.ee.dd.
- Elementos comuns: 11 vencimentos civis, 14 diárias, 30 material de consumo, 39 serviços PJ, 51 obras, 52 equipamentos, 99 a classificar. Desdobramento (dd) facultativo.

### Ambiente da LOA (Planejando > LOA)
- Guias: Despesas, Receitas, Programas, Ações, Organogramas, Recursos, Transferências financeiras, Limites. Filtro Todos / Em elaboração.
- **Não sanciona com cadastro inconsistente ou em elaboração.**
- Widgets: Total planejado; Saldos (entidade/recurso; negativos em despesas); **Solicitações** (vindas de Administrando > Cadastros auxiliares > Solicitações de despesas no Contábil): Aceitar (+) só com LOA **Em elaboração**; Crédito soma; Origem subtrai (se origem > recurso, crédito vira zero); **Devolver** volta a solicitação para Em elaboração. Visibilidade por Acessos por organograma. Tag para emendas.
- +Despesa: Entidade, Organograma, Programa, Ação, Função, Subfunção → +Natureza → +Recurso (vários) → metas físicas → Salvar.

### Limites da LOA
- +Limite; várias origens. Não duplicar Classificação + Tipo de crédito + Entidade + Organograma com Origem vazia; não repetir grupo de origens; "Exclusão do limite" exige Limite; **limite negativo não grava**. Widget "Limites na LOA".

### Alterações orçamentárias da receita (Planejando > LOA)
- A sancionar / Sancionada. +Alteração: tipo, finalidade, receita, impacto, valor (soma dos recursos = valor). Sancionar (data + ato). Reabrir.

### Alterações orçamentárias da despesa (Planejando > LOA) — mesma rotina do Contábil
- 1‑Créditos em elaboração → 2‑Propostas → 3‑Enviado ao legislativo → 4‑Sancionada. +Crédito exige **recurso na despesa e na origem**; "Não considerar para os limites". Concluir/Reabrir proposta, Enviar ao legislativo, Sancionar (ato autorizativo, ato de abertura, data), parecer só na etapa 1. Propostas tipo Crédito/Origem.

### Manutenção da LOA (Planejando > LOA > Manutenção)
- **Sem execução**: basta "Desfazer" a sanção. **Com execução**: usar Manutenção (exige permissão); o orçamento anterior continua liberado no Contábil.
- Etapas: 1) Verificação dos dados (nada em elaboração); 2) Atualização dos saldos (renumera e atualiza); 3) **Validações** (ex.: despesa excluída com empenho → desfazer exclusão, remover empenho ou trocar a despesa do empenho); 4) Ajustes finais (status Sancionado, reenvio ao Transparência, remoção física, reenvio de empenhos para escrituração). Ao fim a LOA volta a Sancionada.
- **Erro "deve conter ao menos uma validação configurada em Lotes de validações"**: criar em Lotes de validações (processos Conclusão e Desfazimento da manutenção) as validações com as descrições exatas: *despesas excluídas com vínculo*; *receitas excluídas com vínculo*; *alteração de elementos com empenhos desdobrados*; *saldo orçamentário da despesa*; *receitas com natureza alterada*. Dúvida → Desenvolvimento Betha.

### Programação financeira (receita e despesa)
- Não depende de LOA sancionada; exige cadastro sem inconsistência. Receita: limitada ao total dos recursos; Despesa: limitada à meta. Ratear por 12 meses, Apagar, Marcadores (SIOPE), +Desdobramento; sincroniza com o Contábil. Conferência: Balancete da despesa com Colunas = "Programado mensal".
