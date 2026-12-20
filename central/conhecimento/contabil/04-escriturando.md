# Contábil Cloud — Menu Escriturando
Fonte: https://contabil.ajuda.betha.cloud/contabil-cloud/ajuda/Escriturando

## Escriturações de documentos
- Lista documentos escriturados (mês/dia à direita). Guias **Saldos**, **Aberturas**, **Encerramento**; botão **Executar fases**; +Lançamento contábil (ajustes manuais).
- **Dívida Ativa** (inscrição, cancelamento, prescrição) entra automaticamente após integração com o **Tributos**; buscar em Pesquisa avançada > Documento ("dívida"/"ativa"). Não confundir com o ambiente **Dívidas** (dívida da entidade com bancos/União).
- Reescrituração em lote: selecionar > Escriturar > Apenas contas contábeis.

## Balancete Dinâmico
- Dados de Contábil, Tesouraria, Planejamento, Convênios, Contratos. Período Anual/Mensal/Diário.
- Filtros: Grupo(s) (ex.: 111, 113), Conta(s) analítica/sintética, Visão (navega no plano).
- Exibição: Apenas saldo atual; **Conta corrente** (por agrupador); **Registro contábil** (formato diário).
- Avançado: Saldos iniciais, Abertura, Diários, Encerramento, "Considerar documento(s) escriturado(s)". **Salvar como** guarda filtros.

## Períodos (contábil)
- Cadeados: verde encerrado, amarelo parcial, cinza aberto. Tela vazia = exercício não iniciado.
- **Iniciar exercício** (admin; seta ao lado de Encerrar): importa saldos/configurações (opcional). Com saldos iniciais/abertura, data **obrigatoriamente 01/01** (outra data gera divergência). Gerar → acompanhar no sino. Conferir abas Saldos e Aberturas. Fases: em Escriturações (ordem manual) ou em Períodos (ordem de Configurando > Processos > Configurações).
- **Validar período**: marcar todas as validações; lotes estaduais (ex.: TCE‑SC); lotes personalizados via atendimento. Erro/Alerta → relatório **[VDC‑G1] Validações Globais**. Boa prática: validar todo mês.
- **Encerrar período**: exige todas as validações com **Sucesso**. "Encerrar exercício" e "Executar as fases" só com data **31/12**. Conferir guia Encerramento; no Balancete Dinâmico os saldos atuais devem ficar zerados (saldo diferente de zero indica inconsistência).
- **Reabrir período**: máx. **30 dias**, limitado ao período encerrado; **antes reabrir o mesmo prazo em Executando > Período financeiro**.

## Problemas comuns
- Saldos iniciais divergentes → data diferente de 01/01; refazer.
- Validação com Erro/Alerta → [VDC‑G1], corrigir, revalidar.
- Reabertura bloqueada → período financeiro não reaberto ou intervalo > 30 dias.
