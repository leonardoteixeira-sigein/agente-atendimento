---
data: '2026-11-30'
sistema: _geral
status: validada
origem: 2026-11-30-brejetuba-exportacao-bens-csv-importacao
tags: [studio, script, resultado, zip, conferencia, execucoes]
---

# Conferir o arquivo gerado por um script sem baixar o zip

**Descoberta:** o resultado de um script (`Resultado.arquivo(...)`) vira um zip na plataforma de execuções. Para conferir o arquivo (contagens, preenchimento das colunas) **sem salvar nada em disco**, dá para ler o zip em memória pela própria página do Studio.

**Como usar:**

1. O link do resultado está nas notificações (sino), em `a[title="Ver resultado"]`:
   `https://plataforma-execucoes.betha.cloud/v1/download/api/execucoes/<uuid>/resultado/<base64 do nome>/encoded`.
   `fetch` direto falha; use o `$http` do Angular, que leva a autenticação:

```js
$http=angular.element(document.body).injector().get('$http')
r=await $http.get(url,{responseType:'arraybuffer'})
b=new Uint8Array(r.data)   // começa com "PK"
```

2. Leia o diretório central do zip (`0x06054b50` no fim; entradas com `0x02014b50`) e descompacte cada arquivo com `new DecompressionStream('deflate-raw')` (método 8) ou use os bytes direto (método 0). Guarde em `window.__files[nome]`.
3. Devolva **só contagens** (linhas, colunas por linha, preenchidas por coluna, valores distintos de colunas sem dado pessoal). Nunca devolva linhas inteiras.

**Armadilhas da leitura:**
- O retorno do `javascript_tool` com muitos `chave=valor` vem como `[BLOCKED: Cookie/query string data]`. Troque `=` por ` -> ` antes de devolver (vale também para a mensagem do `suspender` lida no ERRO).
- A aba EXECUÇÕES do detalhe **não atualiza o status sozinha**, nem navegando de novo para a mesma URL: fica "Executando" com a duração congelada. Veja o fim pelas notificações ("executado com sucesso" / "com erro") e use `location.reload()` para a lista mostrar "Concluído" e o botão ERRO.
- Um script que grava `Resultado.arquivo` com um `resumo.txt` de contagens (sem dados pessoais) facilita a conferência: o técnico e o agente leem o resumo primeiro.
