# EFD‑Reinf (Contábil Cloud → eSocial Cloud)
Fonte: https://contabil.ajuda.betha.cloud/contabil-cloud/prestacao-de-contas/efd-reinf

- Fluxo: Contábil gera → **eSocial Cloud** valida e envia à Receita. Prazo: **dia 15 do mês seguinte** (antecipa se não útil).
- Pré-requisitos: licença eSocial Cloud (ideal **uma por CNPJ**); chave de acesso (Filial/Revenda); script "Interação Contábil Cloud x eSocial – Escrituração Fiscal (EFD‑REINF)"; token da integração (eSocial > Utilitários > Gerenciador de acessos > Integrações > +Integração, natureza "Envio de carga para o esocial").

## Configuração
1. Configurando > Parâmetros > EFD‑Reinf (EFR; tipo de entidade; isenta; responsável; chave).
2. Lupa > Recursos > Deduções e Reembolsos (previdência, dependentes, plano de saúde, prestadores).
3. Credor, aba EFD‑Reinf: produtor rural / prestador (CPRB) / beneficiário PF‑PJ + **natureza do rendimento** (Tabela 01; 13º, RRA).
4. Empenho: produtor rural (ícone trator) → Contribuição sobre a folha + **Indicativo da aquisição**; prestador (ícone ferramentas) → CPRB + **Indicativo de obra de construção civil** (empenhos de Contratos vêm preenchidos).
5. Comprovante: produtor rural → INSS, RAT, SENAR (mesmo zerados); prestador → serviço (Tabela 06), base, retenção, subcontratadas, aposentadoria especial; beneficiário → Retenções na fonte (IR, PIS, COFINS, CSLL, Agregado).

## Eventos
| Evento | O quê | Geração |
|---|---|---|
| R‑1000 | Contribuinte (primeiro) | Manual: Salvar e realizar carga inicial > Eventos de tabela |
| R‑2010 | Retenção previdenciária – serviços tomados | Automática na **liquidação** |
| R‑2040 | Repasse a associação desportiva | Automática no pagamento (marcador) |
| R‑2055 | Aquisição de produção rural | Automática na liquidação |
| R‑4010 / R‑4020 | Pagamentos a PF / PJ | Automática no **pagamento** |
| R‑2099 / R‑2098 | Fecha / reabre série R‑2000 | Manual |
| R‑4099 | Fecha/reabre série R‑4000 | Manual |
| R‑9000 | Exclusão (R‑2010/2040/2055) | Manual (se já fechado, reabrir com R‑2098) |
- Séries R‑2000 (previdenciária) e R‑4000 (IR/CSRF) são independentes; consolidação só após R‑2099/R‑4099.
- R‑2099 com certificado **A3**: validar no e‑CAC pelo recibo e informar em eSocial > Envios federais > Validar manualmente (sugestão: usar A1).

## Retificação
1. Reabrir (R‑2098/R‑4099) se encerrado → 2. corrigir a origem (liquidação/pagamento; R‑1000 reenviar manual) → 3. eSocial > Corrigindo dados > Domínios integrados: confirmar novas versões → 4. reenviar fechamento → 5. Comunicando > Envio federal.

## Erros comuns
- RRA/decisão judicial com erro (naturezas 11001/11002/11003): eSocial > Corrigindo dados > Correções de bases > Domínios integrados > **< / > CONTEÚDO** → preencher processo, despesas, advogado.
- Empenho não gera R‑2055/R‑2010: Indicativo da aquisição "0 – Nenhuma" ou indicativo de obra "3 – Nenhum" → ajustar no empenho.
- Comprovante de prestador sem serviços: vai ao eSocial mas é descartado no R‑2010.
- Pagamento sem retenção "sumiu": se o beneficiário teve IR retido no ano, **todos** os pagamentos são obrigatórios → reabrir R‑4000, incluir, fechar. Pagamento sem retenção: PJ só valor bruto; PF valor bruto + rendimento isento + tipo de isenção.
- Dados de entidades misturados: uma licença para vários CNPJs → uma por CNPJ.
- R‑1000 não gerado: natureza jurídica 133‑3 (fundo da adm. direta municipal) ou mesmo CNPJ da prefeitura (R‑1000 é único por CNPJ).
- Envio sem movimento não é mais obrigatório (IN RFB 2043/2021).
