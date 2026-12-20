---
data: '2026-12-03'
sistema: contabil
status: validada
origem: 2026-12-03-porto-real-bloqueios-desbloqueios
tags: [bloqueio, desbloqueio, recursos, criterio, estadoCadastro]
---

# Bloqueios e desbloqueios por recurso: campos, filtros e o que não filtra

**Descobertas (fonte `[AGENTE] Fonte - Bloqueios e desbloqueios`, execuções "Concluído"):**

- `Dados.contabilidade.v1.recursos.bloqueios` traz uma linha por bloqueio × recurso: `recursoVinculo(valor, recurso(id, numero))`, `bloqueio(id, data, finalidade, entidade(id, nome), despesa(numero, organograma(numero, descricao), funcao(numero), subfuncao(numero), programa(numero), acao(numero), natureza(numero)))`.
- O bloqueio **não tem campo `numero`**. O "número do bloqueio" do relatório é `bloqueio.id`. Confirme com o cliente se é o número da tela.
- `recursos.desbloqueios` traz `recursoVinculo(valor, recurso(id))` e `desbloqueio(data, bloqueio(id))`. Some por `"${bloqueio.id}|${recurso.id}"` para cruzar com o bloqueio no mesmo recurso.
- Um bloqueio pode ter mais de um recurso (213 bloqueios viraram 216 linhas no teste).

**Erro:** "leitura dos dados da fonte contabilidade.v1.recursos.desbloqueios.busca, motivo: Verifique os filtros e ordenações informados".
**Causa:** `desbloqueio.bloqueio.estadoCadastro.prontoOuEmConversao` não está nas expressões filtráveis do tema (API de metadados, `expressions`). `desbloqueio.estadoCadastro.prontoOuEmConversao` e `desbloqueio.bloqueio.exercicio.ano`, `.entidade.id`, `.despesa.numero`, `.despesa.natureza.numero` filtram.
**Correção:** aplique a situação do bloqueio só na busca de bloqueios (`bloqueio.estadoCadastro.prontoOuEmConversao = true`). Na de desbloqueios, use a do próprio desbloqueio. Desbloqueio de bloqueio fora da lista simplesmente não encontra par no mapa.

**Natureza "começa com":** o parâmetro de lista devolve o número completo (`33903900000000`). Para virar prefixo, tire os níveis finais zerados pela máscara de `configuracoesCloud(ano)` (`NATUREZA_DESPESA`) e filtre `natureza.numero like '339039%'` (um `or` por item escolhido). Conferido contra filtragem em memória com `startsWith`: mesmos totais. Em 2026-12-04 o técnico trocou esse parâmetro por lista múltipla indefinida, com a natureza digitada sem máscara: ver `conhecimento/_geral/licoes/2026-12-04-lista-multipla-indefinida.md`.
