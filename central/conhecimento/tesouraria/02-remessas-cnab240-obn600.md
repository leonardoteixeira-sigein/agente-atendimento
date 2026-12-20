# Tesouraria Cloud — Remessas bancárias (CNAB240 / CEF e OBN600 / BB)
Fontes: https://contabil.ajuda.betha.cloud/tesouraria/Manuais/cnab240 e .../obn600

## CNAB240 (BB e Caixa)
Pré-requisitos:
- Script do banco (modelos em Utilitários > Gerenciador de scripts).
- Credor ente público: código de órgão público em **Natureza jurídica** (Dados pessoais) → campo A.12 (pos. 30–33).
- Campos adicionais da **conta pagadora** (Administrando > Bancários > Contas): **Código do Convênio** (BB e CEF; 0.07 e 1.11), **Código do compromisso** (só CEF; 1.13), **Parâmetro de transmissão** (só CEF; 0.08 e 1.14). Só aparecem se criados em Utilitários > Campos adicionais > +Editor (agrupador em Contas bancárias).
- Campos adicionais do **Pagamento**: orquestrados pela Betha só se a entidade não tiver outros campos adicionais; senão criar manualmente: *Data de agendamento* (Data, `dataAgendamento`) e *Motivo* (lista, `motivoA32`, opções da Portaria 1.052/2025).
- **Portaria FNDE/STN 1.052/2025** (finalidades FUNDEB, a partir de 2026): CEF → Segmento A, A.32 (pos. 178–217); BB → Segmento A, 27.3A (pos. 225–226). Não obrigatório, sem validação.
Geração: Pagamentos > etapa **2 – Pago** > Filtrar por Ordem bancária > Ações > Remessa bancária > Gerar arquivo de envio > escolher configuração > Gerar → descompactar e salvar na pasta do banco/Nexxera.

## OBN600 (somente Banco do Brasil)
- Só BB; só **DOC, TED e ordem bancária** (registros tipo 2). **Não gera boleto, código de barras, fatura, DARF, PIX.** **Não há arquivo de retorno** (melhoria futura).
- Configurando > Parâmetros > Remessas bancárias > +Configuração (script BB, banco BB).
- Campo adicional em Pagamentos: agrupador "OBN600", campo lista "Finalidade FUNDEB" (`finalidadeFundebObn600`): 001 magistério; 003 outros profissionais da educação básica; 000 não se aplica. Finalidade sai no registro 2, pos. 335–337.
- Entidade com campos personalizados não recebe atualização automática: técnico importa com a chave de exportação informada na página (válida até 31/12/2026).
- Geração: Pagamentos > 2 – Pago > guia Ordens bancárias > engrenagem > Gerar arquivo de envio > Gerar; acompanhar no sino; descompactar e importar (Nexxera/internet banking).
- Outro banco além de BB/CEF → arquivo personalizado via atendimento.
