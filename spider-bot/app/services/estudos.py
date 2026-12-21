
from app.api_client import requisitar_api


def listar_estudos() -> list[dict]:
    """Retorna os registros de estudo cadastrados."""

    dados = requisitar_api("/estudos")

    if not isinstance(dados, list):
        raise ValueError(
            "Formato inesperado ao consultar os estudos."
        )

    if not all(isinstance(estudo, dict) for estudo in dados):
        raise ValueError(
            "A API retornou registros de estudo em formato inválido."
        )

    return dados
