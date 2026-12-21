
from app.api_client import requisitar_api


def listar_metas_ativas() -> list[dict]:
    """Retorna somente metas que não foram arquivadas."""

    dados = requisitar_api("/metas")

    if not isinstance(dados, list):
        raise ValueError(
            "Formato inesperado ao consultar as metas."
        )

    if not all(isinstance(meta, dict) for meta in dados):
        raise ValueError(
            "A API retornou registros de metas em formato inválido."
        )

    if not all(
        isinstance(meta.get("arquivada", False), bool)
        for meta in dados
    ):
        raise ValueError(
            "A API retornou um estado de arquivamento inválido."
        )

    return [
        meta for meta in dados
        if not meta.get("arquivada", False)
    ]
