# Central de Atendimentos (piloto)

Junta os tickets do Movidesk e os chats do BootComp num painel. Agentes por linha (Contábil, Tesouraria,
Planejamento, Prestação de contas) preparam o rascunho usando o **seu Claude Code**: nenhuma API paga. Nada vai
ao cliente sem o seu clique em **Enviar ao cliente**, e a Central nunca resolve, fecha ou cancela ticket.

## Instalar (uma vez)
1. Dê dois cliques em `instalar.cmd`. Ele precisa do Python 3.11 (`py`).
2. O Claude Code precisa estar instalado e logado (`claude` em `%USERPROFILE%\.local\bin`).

## Usar todo dia
1. Dê dois cliques em `iniciar.cmd`. Abrem duas janelas, a Central e o agente local, e o navegador em
   http://127.0.0.1:8000. **Deixe as duas janelas abertas.** Fechar a janela da Central desliga tudo.
2. Deixe o Movidesk logado no Chrome. A aba aberta ajuda, mas não é obrigatória. Para os chats, deixe a aba
   do BootComp aberta.

## Extensão do Chrome (uma vez)
1. Abra `chrome://extensions`, ligue o **Modo do desenvolvedor**, clique em **Carregar sem compactação** e
   escolha a pasta `extensao`.
2. Na Central, vá em **Configurações** e clique em **Copiar** ao lado da chave.
3. Clique no ícone da extensão, cole a chave e clique em **Salvar e testar**.
4. Volte em **Configurações** e cole o **ID da extensão**, que aparece em `chrome://extensions`. Assim o envio
   ao Movidesk sai na hora.

## Como funciona
- A cada 2 minutos, dentro do horário configurado, a Central lê as duas filas do Movidesk. A **primeira leitura
  só traz os tickets**: não aplica macro, não muda status e não faz rascunho.
- Ticket novo de Contábil, Tesouraria ou Planejamento vai sozinho para o agente da linha. Se já existe um caso
  resolvido parecido na base, o rascunho sai da base, sem gastar o seu plano. Prestação de contas e tickets
  sem linha esperam o seu clique em **Gerar rascunho**.
- Quando o rascunho fica pronto, chega uma notificação do Windows. Basta clicar nela.
- O que você **envia** ou **salva** vira caso na Base de conhecimento, sempre sem dados pessoais. A confiança do
  caso sobe quando você aprova o rascunho sem mudar e cai quando você corrige.

## Ações automáticas no Movidesk
Ligadas, elas funcionam como no projeto antigo:
- na fila do time, a Central aplica a macro "Atribuir pra mim e iniciar atendimento", com a saudação;
- na sua fila, muda o status para "Em atendimento".

Para ligar ou desligar, use **Configurações › Ações automáticas**. No piloto elas começam **desligadas**
(`ACOES_AUTOMATICAS=0` no `.env`). Ligue depois do primeiro teste.

## Onde ficam as coisas
- `dados\central.db`: o banco (atendimentos, casos e configurações). Para fazer backup, copie a pasta `dados`.
- `dados\chave.txt`: a chave usada pela extensão e pelo agente local. Trate como senha.
- `agentes\*.md`: as instruções de cada agente. `agentes\_regras.md` traz as regras que valem para todos,
  entre elas responder só em JSON.
- `.env`: as configurações: filas, horário, status, macros e o modelo do Claude (`CLAUDE_MODELO=sonnet`).

## Testes
```
.venv\Scripts\python -m pytest -q
```
