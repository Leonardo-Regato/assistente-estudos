
from app.api_client import requisitar_api


def _validar_periodo(dias: int) -> None:
    if isinstance(dias, bool) or not isinstance(dias, int):
        raise ValueError("O período precisa ser informado em dias inteiros.")

    if dias < 1:
        raise ValueError("O período precisa ser de pelo menos 1 dia.")


def _consultar_relatorio(endpoint: str, dias: int) -> list[dict]:
    _validar_periodo(dias)

    dados = requisitar_api(
        endpoint,
        params={"dias": dias}
    )

    if not isinstance(dados, list):
        raise ValueError(
            "A API retornou um formato inválido para o relatório."
        )

    if not all(isinstance(item, dict) for item in dados):
        raise ValueError(
            "O relatório contém registros em formato inválido."
        )

    return dados


def relatorio_materias(dias: int = 7) -> list[dict]:
    """Retorna o relatório de estudos agrupado por matéria."""
    return _consultar_relatorio("/relatorios/materias", dias)


def relatorio_dias(dias: int = 7) -> list[dict]:
    """Retorna o relatório de estudos agrupado por dia."""
    return _consultar_relatorio("/relatorios/dias", dias)
