
import os
from pathlib import Path

import requests
from dotenv import load_dotenv


# Localiza o .env na raiz do SpiderBot.
DIRETORIO_PROJETO = Path(__file__).resolve().parents[1]
ARQUIVO_ENV = DIRETORIO_PROJETO / ".env"

load_dotenv(dotenv_path=ARQUIVO_ENV)

WEBHOOK_URL = os.getenv("DISCORD_WEBHOOK_URL")

TIMEOUT = 10


def enviar_mensagem(mensagem: str) -> bool:
    if not WEBHOOK_URL:
        raise ValueError(
            "Webhook não configurado no arquivo .env."
        )

    if not mensagem or not mensagem.strip():
        raise ValueError(
            "Não é possível enviar uma mensagem vazia ao Discord."
        )

    try:
        resposta = requests.post(
            WEBHOOK_URL,
            json={"content": mensagem},
            timeout=TIMEOUT
        )

        resposta.raise_for_status()

        return True

    except requests.exceptions.Timeout as erro:
        raise RuntimeError(
            "O Discord demorou demais para responder."
        ) from erro

    except requests.exceptions.ConnectionError as erro:
        raise RuntimeError(
            "Não foi possível conectar ao Discord."
        ) from erro

    except requests.exceptions.HTTPError as erro:
        status = (
            erro.response.status_code
            if erro.response is not None
            else "desconhecido"
        )

        if status == 429:
            raise RuntimeError(
                "Limite de requisições do Discord atingido."
            ) from erro

        if status == 404:
            raise RuntimeError(
                "Webhook não encontrado ou inválido."
            ) from erro

        if status in (401, 403):
            raise RuntimeError(
                "O Discord recusou o acesso ao webhook. "
                "Verifique se ele ainda é válido."
            ) from erro

        raise RuntimeError(
            f"Discord retornou um erro HTTP: {status}."
        ) from erro

    except requests.exceptions.RequestException as erro:
        raise RuntimeError(
            "Ocorreu um erro ao enviar a mensagem."
        ) from erro
