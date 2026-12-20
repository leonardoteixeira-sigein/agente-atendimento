# Contábil Cloud — Menu Configurando
Fonte: https://contabil.ajuda.betha.cloud/contabil-cloud/ajuda/Configurando

## Parâmetros
### Parâmetros (Configurando > Parâmetros > Parâmetros)
- **Efetivar retenção** (por entidade): Na liquidação | No pagamento | Individual por retenção.
  - **Não altera se já houver retenção vinculada a trâmite de empenho no exercício.**
  - No Pagamento/Anulação de pagamento, o quadro Retenções só aparece se o parâmetro do **exercício de origem** for "No pagamento" ou "Individual".
- **Responsáveis** (entidade/exercício): *Na liquidação (ateste)* → exige Data do ateste + Responsável; *No pagamento* → campo Responsável no pagamento de empenho e despesa extra. Responsáveis em Administrando > Pessoas > Responsáveis com **período de responsabilidade** (fora do período não aparece).
- **Utilizar ordem de baixa**: Liquidação, Despesa extra e Devolução de receita pré-definem conta do credor e conta pagadora (carregadas na baixa/pagamento).

### Portal da transparência Fly
- Interação Contábil ↔ Transparência; configurado pela implantação. **Chave de acesso pode expirar** → envio para; verificar chave e acionar atendimento.

### Portal da transparência Cloud (envio ao Portal federal – LAI)
- Chave de acesso (catálogo de APIs do Portal da Transparência gov.br), e-mail de retorno, data/hora do último envio.
- **Carga inicial**: seta > "Salvar e realizar carga inicial" > Data inicial + Layouts > Realizar carga. Apagar dados: opção de exclusão + layouts > Realizar carga.
- Envio periódico: agendar script em Utilitários > Gerenciador de scripts. Guia Envio de relatórios (configurados no Transparência Cloud).

### EFD‑Reinf (Configurando > Parâmetros > EFD‑Reinf)
- **É Ente Federativo Responsável (EFR)?** Sim = prefeitura/entidades com CNPJ da prefeitura. Não = fundos, RPPS, câmara → informar EFR (credor do município) e **Tipo de entidade**: Unidade Gestora ou Dependente do Orçamento, conforme licenças do **eSocial Cloud** (1 licença só na prefeitura → demais Dependentes; licença para cada → Gestoras).
- Entidade beneficente/isenta: só se for de fato. Responsável pelas informações. Script: "Interação Contábil Cloud x eSocial – Escrituração Fiscal (EFD‑REINF)". Painel Última carga: Pendente / Em andamento / Finalizada.

## Escrituração
### Plano de contas
- Base MCASP/PCASP (STN atualiza para o exercício seguinte). Um plano serve várias entidades/exercícios; **um único plano por exercício**.
- Plano com movimentação não pode ser trocado/excluído (excluir movimentações antes).
- Ordem: **criar configuração (níveis) → depois contas**. Engrenagem: Editar, Duplicar. Desdobrar só em sintéticas.
- Restrições: não excluir sintética com analíticas; não alterar máscara de conta com desdobramento ou já escriturada; não excluir conta com registros contábeis.
- Pesquisa por descrição ou máscara (com ou sem pontos).

### Eventos contábeis
- Atualizar para listar. Eventos padrão seguem base federal; **alterar só com técnico**. Criar só o que falta.
- Campos: Número/Vigência, Título, **Documento** (ou subdocumento, ex.: "Receita PPA: Meta financeira"), **Abrangência** (principal / estorno / ambos — Empenho exige ambos; Bloqueio não tem estorno), **Aplicabilidade** (Obrigatório; Sugestão — pode ser removido; Manual — para Lançamento contábil), **Condição** (script BFC), Histórico/Histórico de estorno (scripts), **Roteiro** (contas, D/C, Par.); conta sintética exige **Desdobramento**.
- Migração do Desktop: evento com Documento = Todos (Aplicabilidade Manual), roteiro com "X" no D e no C. Reescriturar não atualiza agrupadores de contas correntes manuais; apagar a escrituração os remove.
- **Desdobramento de contas**: cria/identifica a analítica automaticamente (ex.: uma conta por conta bancária) via condições, scripts, Equivalências. Padronização estadual é de responsabilidade da Revenda/Filial.

### Regras de documentos
- Regras por plano (ex.: PCASP) e critérios de descarte. Status **Inconsistente** → Condição (script) + mensagem. Editar script: Executar → Salvar.

### Contas correntes
- Agrupador do desdobramento exigido pela conta (nível mais detalhado), seguindo layouts **SICONFI/TCE**. Pré‑requisito: Componentes.
- Campos: Descrição, Lote (por estado; **Gerencial** aceita peculiaridades do cliente), Vigência, Componentes. Engrenagem > Adicionar conta contábil.

### Componentes
- Buscas de dados (credor, recurso, despesa, receita…) que formam as contas correntes. **SC e PR**: pacote mantido pela Betha; demais estados: mantido pelas **revendas**.
- Configuração: Numérico, Data, Alfanumérico, Lista; Fonte de dados; Documentos; Condição (BFC).

### Equivalências
- Desdobramentos que os eventos usam (por entidade e plano). Ex.: natureza 3.3.95.01… movimenta 2.1.2.3.4.01.02 (Financiamentos habitacionais). Contas bancárias ↔ contas contábeis também aqui.
- **Não edita/exclui se houver movimentação escriturada com a equivalência.**

## Erros comuns
| Situação | Causa | Solução |
|---|---|---|
| Não altera "Efetivar retenção" | Retenção já vinculada no exercício | Desfazer vínculos antes |
| Responsável não aparece na liquidação | Período de responsabilidade não cobre a data | Ajustar em Pessoas > Responsáveis |
| Não troca plano de contas | Já há movimentações | Excluir movimentações da configuração anterior |
| Não exclui sintética | Tem analíticas | Excluir/realocar analíticas |
| Não altera máscara | Conta desdobrada/escriturada | Manter ou recriar |
| Portal da Transparência parou | Chave expirada | Atualizar chave / atendimento |
| "Tipo de entidade" não aparece (Reinf) | EFR = Sim | Marcar Não |
| Equivalência não edita | Há escrituração | Remover movimentações antes |
| Condição/histórico falha | Script BFC | Encaminhar a técnico |
