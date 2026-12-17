from app.api_client import requisitar_api


def listar_metas_ativas():
    """Retorna somente metas que não foram arquivadas."""
    dados = requisitar_api("/metas")
    if not isinstance(dados, list):
        raise ValueError("Formato inesperado ao consultar as metas.")
    return [meta for meta in dados if not meta.get("arquivada", False)]
