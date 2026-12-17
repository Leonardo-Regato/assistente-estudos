from app.api_client import requisitar_api


def relatorio_materias(dias: int = 7):
    if dias < 1:
        raise ValueError("O período precisa ser de pelo menos 1 dia.")
    return requisitar_api("/relatorios/materias", params={"dias": dias})


def relatorio_dias(dias: int = 7):
    if dias < 1:
        raise ValueError("O período precisa ser de pelo menos 1 dia.")
    return requisitar_api("/relatorios/dias", params={"dias": dias})
