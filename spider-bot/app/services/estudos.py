from app.api_client import requisitar_api


def listar_estudos():
    """Retorna os registros de estudo cadastrados."""
    dados = requisitar_api("/estudos")
    if not isinstance(dados, list):
        raise ValueError("Formato inesperado ao consultar os estudos.")
    return dados
