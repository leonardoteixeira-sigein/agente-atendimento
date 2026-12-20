# Tesouraria Cloud — Visão geral e Configurando
Fontes: https://contabil.ajuda.betha.cloud/tesouraria/ajuda/Visao-geral e .../Configurando

## Visão geral
- URL **tesouraria.betha.cloud**; login da Central do Usuário; permissões por entidade/módulo no **Gerenciador de acessos** (sem permissão não acessa a entidade).
- Entrada: login → Entidade + Exercício/Movimentação (pode "Abrir movimentação" já aqui) → Visão geral.
- Atalhos: Arrecadações, Pagamentos, Transferências bancárias, Gestão bancária, Conciliação bancária, Devoluções de receita.
- Menus: Configurando, Administrando, Executando. Suporte (chamado/chat) e lupa (pesquisa de funcionalidades).
- **Integração com o Contábil Cloud**: pagamentos, recebimentos, transferências e devoluções originados no Contábil são visualizados/classificados na Tesouraria; arrecadações podem ser lançadas na Tesouraria de forma incremental. Controle de cheques.

## Parâmetros (Configurando > Parâmetros > Parâmetros)
- **Reconhecer automaticamente documentos da contabilidade**: desmarcado (padrão) → arrecadações, anulações, pagamentos e anulações de pagamento feitos no Contábil exigem **reconhecimento manual** no widget **Pendências da Contabilidade**. Marcado → entram direto.
- **Controlar movimentação diária nos cadastros**: marcado → só lança com **Movimento aberto**; desmarcado → sem restrição.
- Em ambos: o **Período financeiro do Contábil** precisa estar aberto; senão nenhuma movimentação bancária/dinheiro.

## Movimentos (Parâmetros > Movimentos, ou barra superior)
- +Movimento (data de abertura, observações). Com "Sem movimento" selecionado: só consulta.
- Fechar: ícone da barra ou Outras opções > Fechar movimento. Reabrir: Outras opções > Reabrir (edita data/observação).

## Remessas bancárias
- Layouts nativos: **CNAB240** (Caixa e Banco do Brasil) e **OBN600** (só Banco do Brasil). Outros bancos: script customizado via atendimento.
- +Configuração: descrição, script, banco (compatível). **Um arquivo de remessa por pacote de pagamento.**
- Gerar em: Executando > Processos > Pagamentos > Pago > Ordem bancária.

## Critérios da conciliação
- Script de conciliação automática; padrão = **tipo do lançamento + valor + data**. Customizar sempre em **novo cadastro** (cópia), para não perder atualizações da Betha; edição de script só por técnico.

## Portal da Transparência Fly / Envio de relatórios
- Chave de acesso, e-mail de retorno, exercício do primeiro envio, script → Salvar → Enviar. Agendar no Gerenciador de scripts.

## Implantação (técnico)
- **Parâmetros de implantação**: data de início dos trabalhos — saldos bancários só a partir dela. Config. de recursos é **por database (município)**: a data mais antiga entre as entidades vale para todas. Usada no saldo de disponibilidade por fonte.
- **Saldo inicial em dinheiro**: com controle diário, exige movimento aberto (data herdada). Valor, sinal +/–, finalidade, recursos → Salvar / Gerar saldos iniciais.

## Problemas comuns
- Cadastro bloqueado → movimento fechado/não selecionado ou período financeiro do Contábil fechado.
- Remessa incompatível → script × banco (OBN600 só BB).
- Conciliação não casa → critério padrão não atende; pedir critério customizado.
- Transparência sem envio → chave, exercício inicial, agendamento.
