
import os
from pathlib import Path

import requests
from dotenv import load_dotenv


# Localiza o .env na raiz do SpiderBot.
DIRETORIO_PROJETO = Path(__file__).resolve().parents[1]
ARQUIVO_ENV = DIRETORIO_PROJETO / ".env"

load_dotenv(dotenv_path=ARQUIVO_ENV)

API_BASE_URL = os.getenv(
    "ASSISTENTE_API_URL",
    "http://127.0.0.1:8000"
).rstrip("/")

TIMEOUT = 10


class ErroIntegracaoAPI(RuntimeError):
    """Erro tratado na comunicação com a API do Assistente de Estudos."""


def requisitar_api(endpoint: str, params: dict | None = None):
    endpoint = endpoint.lstrip("/")
    url = f"{API_BASE_URL}/{endpoint}"

    try:
        resposta = requests.get(
            url,
            params=params,
            timeout=TIMEOUT
        )

        resposta.raise_for_status()
        return resposta.json()

    except requests.exceptions.ConnectionError as erro:
        raise ErroIntegracaoAPI(
            "Não foi possível conectar ao Assistente de Estudos. "
            "Verifique se a API está rodando."
        ) from erro

    except requests.exceptions.Timeout as erro:
        raise ErroIntegracaoAPI(
            "A API do Assistente de Estudos demorou demais para responder."
        ) from erro

    except requests.exceptions.HTTPError as erro:
        status = (
            erro.response.status_code
            if erro.response is not None
            else "desconhecido"
        )

        raise ErroIntegracaoAPI(
            f"A API do Assistente de Estudos retornou HTTP {status}."
        ) from erro

    except requests.exceptions.JSONDecodeError as erro:
        raise ErroIntegracaoAPI(
            "A API respondeu, mas retornou um JSON inválido."
        ) from erro

    except requests.exceptions.RequestException as erro:
        raise ErroIntegracaoAPI(
            "Ocorreu um erro ao consultar o Assistente de Estudos."
        ) from erro
