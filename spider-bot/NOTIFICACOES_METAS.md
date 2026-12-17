# Notificações de metas no Discord

Este complemento consulta as metas ativas na API e envia uma mensagem ao webhook quando uma meta aparece pela primeira vez ou quando seu progresso, percentual, status, alvo ou prazo muda.

## Instalação

Copie os arquivos da pasta `app/` para a pasta `app/` existente no SpiderBot. Crie a pasta `data/` na raiz do projeto (o arquivo `.gitkeep` ajuda a mantê-la no Git).

Confirme que o `.env` já contém:
- `ASSISTENTE_API_URL=http://127.0.0.1:8000`
- `DISCORD_WEBHOOK_URL` configurado

Não compartilhe nem versione o `.env`.

Adicione as duas linhas de `.gitignore.append` ao `.gitignore` existente. Não substitua o arquivo inteiro.

## Execução manual

Com o Assistente de Estudos ligado, execute na raiz do SpiderBot:

```bash
python -m app.notificar_metas
```

Na primeira execução, as metas ativas encontradas são notificadas. Nas próximas execuções, só há nova mensagem quando os campos acompanhados mudam. O estado fica salvo localmente em `data/estado_notificacoes_metas.json`.

## Automação

Para executar automaticamente, agende o comando acima no Agendador de Tarefas do Windows, por exemplo uma vez por dia. O SpiderBot precisa estar no mesmo computador que a API local.

Este módulo não cria nem altera metas. Apenas consulta a API e envia notificações.
