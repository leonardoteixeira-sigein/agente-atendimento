---
data: '2026-11-30'
sistema: _geral
status: validada
origem: 2026-11-30-resende-descompressao-salarial
tags: [studio, parametros, lista-estatica, lista-multipla, valor-padrao, select2, angular]
---

# Lista estática com muitas opções (e valores padrão) e como esvaziar uma lista múltipla no diálogo de execução

**Descoberta 1, preencher as opções de uma lista estática pelo modelo da tela:** digitar 30 opções célula a célula na grade é lento. A grade é um `ng-repeat` sobre `opcoesListaEstaticaDefinida`. Cada opção é `{valorItem, descricao, valorPadrao}`.
- No editor de **script**, o controlador é `cadastroCtrl`; no de **relatório**, `vm`.
- Depois de preencher, chame `setarOpcaoComoPadraoListaEstatica(0)`. Ela recalcula o "Valor padrão" da lista múltipla a partir de todos os `valorPadrao: true`: se não chamar, só a primeira opção fica como padrão.
- Antes, escolha Tipo = Lista múltipla e Opções = Estática, e crie uma linha na grade (clique numa célula).

```js
row=document.querySelector('tr[ng-repeat="opcao in vm.opcoesListaEstaticaDefinida"]') // ou cadastroCtrl no script
sc=angular.element(row).scope(); c=sc.vm // ou sc.cadastroCtrl
c.opcoesListaEstaticaDefinida.length=0
opcoes.forEach(o=>c.opcoesListaEstaticaDefinida.push({valorItem:String(o[0]), descricao:o[0]+' - '+o[1], valorPadrao:!!o[2]}))
sc.$apply(); c.setarOpcaoComoPadraoListaEstatica(0); sc.$apply()
```
Confira no campo "Valor padrão" (desabilitado) e salve pelo último botão "Salvar" visível. No script, a lista é lida com `parametros.p_x?.selecionados` (cada item tem `.valor`). Sem nada marcado, a lista vem vazia.

**Descoberta 2, esvaziar a lista múltipla no diálogo de execução:** disparar `click` por JS no × das opções não remove nada e ainda limpou a Entidade. Clicar de verdade no × funciona, mas uma opção por vez. O que funcionou para todas:

```js
cont=document.querySelector('.modal-dialog .select2-search-choice').closest('.select2-container')
jQuery(cont.nextElementSibling).select2('data', []); jQuery(cont.nextElementSibling).trigger('change')
```
Depois disso, confira a Entidade de novo e escolha outra vez se precisar.
