import os
import requests
from dotenv import load_dotenv

load_dotenv()

WEBHOOK_URL = os.getenv("DISCORD_WEBHOOK_URL")


def enviar_mensagem(mensagem):
    if not WEBHOOK_URL:
        raise ValueError("Webhook não configurado no arquivo .env")
    try:
        resposta = requests.post(
            WEBHOOK_URL,
            json={"content": mensagem},
            timeout=10
        )

        resposta.raise_for_status()

    except requests.exceptions.Timeout:
        raise RuntimeError("O Discord demorou demais para responder.")

    except requests.exceptions.ConnectionError:
        raise RuntimeError("Não foi possível conectar ao Discord.")

    except requests.exceptions.HTTPError:
        status = resposta.status_code

        if status == 429:
            raise RuntimeError("Limite de requisições do Discord atingido.")

        if status == 404:
            raise RuntimeError("Webhook não encontrado ou inválido.")

        raise RuntimeError(
            f"Discord retornou um erro HTTP: {status}"
        )

    except requests.exceptions.RequestException:
        raise RuntimeError("Ocorreu um erro ao enviar a mensagem.")

