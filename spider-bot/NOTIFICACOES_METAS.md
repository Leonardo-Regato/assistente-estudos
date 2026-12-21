
# SpiderBot — Notificações e automação

O SpiderBot é um serviço integrado ao Assistente de Estudos que consulta a API e envia notificações para um canal do Discord por meio de webhook.

## Requisitos

- Python instalado.
- Assistente de Estudos com a API em execução.
- Webhook do Discord configurado.
- Dependências instaladas com:

```bash
pip install -r requirements.txt
```

## Configuração

O arquivo `.env`, localizado na raiz do SpiderBot, deve conter:

```env
ASSISTENTE_API_URL=http://127.0.0.1:8000
DISCORD_WEBHOOK_URL=sua_url_do_webhook
```

Não compartilhe nem versione o arquivo `.env`.

## Funcionalidades

### 1. Notificações de metas

O SpiderBot consulta as metas ativas na API e envia notificações ao Discord quando:

- Uma meta aparece pela primeira vez.
- O progresso em minutos muda.
- O percentual de conclusão muda.
- O status muda.
- O valor da meta muda.
- O prazo final muda.

O estado das notificações é armazenado localmente em:

`data/estado_notificacoes_metas.json`

O sistema evita notificações duplicadas quando não há alterações nas metas.

### 2. Resumo de estudos

Gera um resumo dos estudos realizados nos últimos sete dias, apresentando:

- Tempo total estudado.
- Tempo de estudo por matéria.
- Quantidade de registros.
- Período analisado.

O resumo é enviado automaticamente aos domingos, a partir das 20h.

O controle de envio fica em:

`data/estado_resumo_semanal.json`

### 3. Verificação automática

O agendador executa:

- Verificação de alterações nas metas a cada hora.
- Tentativas de envio do resumo semanal a cada 15 minutos, caso ainda não tenha sido enviado no domingo após as 20h.

O estado é salvo somente após o envio bem-sucedido do resumo.

## Execução manual

Na raiz do SpiderBot, execute:

```bash
python -m app.main
```

Para testar a integração com a API:

```bash
python -m app.testar_integracao
```

Para verificar as metas manualmente:

```bash
python -m app.notificar_metas
```

Para enviar o resumo manualmente:

```bash
python -m app.notificar_resumo
```

## Execução automática

Para iniciar o agendador:

```bash
python -m app.executar_automatico
```

Mantenha o processo em execução para que as verificações e notificações automáticas aconteçam.

Para encerrar, pressione `Ctrl + C`.

## Estrutura de integração

O SpiderBot não cria, edita ou exclui registros no Assistente de Estudos.

Sua função é consultar os dados disponibilizados pela API, processar as informações e enviar notificações ao Discord.
