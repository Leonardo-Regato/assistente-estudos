
from collections import defaultdict
from datetime import date, timedelta

from app.services.estudos import listar_estudos


def gerar_resumo_estudos(dias: int = 7) -> str:
    """Gera um resumo dos estudos registrados no período informado."""

    if isinstance(dias, bool) or not isinstance(dias, int) or dias < 1:
        raise ValueError("O período precisa ser de pelo menos 1 dia inteiro.")

    estudos = listar_estudos()

    hoje = date.today()
    inicio_periodo = hoje - timedelta(days=dias - 1)

    minutos_por_materia = defaultdict(int)
    registros_validos = 0

    for estudo in estudos:
        try:
            data_estudo = date.fromisoformat(estudo["data"])
            materia = estudo["materia"]
            minutos = estudo["minutos"]

            if not isinstance(materia, str) or not materia.strip():
                continue

            if isinstance(minutos, bool) or not isinstance(minutos, int) or minutos <= 0:
                continue

        except (KeyError, TypeError, ValueError):
            continue

        if not inicio_periodo <= data_estudo <= hoje:
            continue

        materia = materia.strip().title()

        minutos_por_materia[materia] += minutos
        registros_validos += 1

    total_minutos = sum(minutos_por_materia.values())

    if not registros_validos:
        return (
            "📚 **Resumo dos estudos**\n\n"
            f"Período: {inicio_periodo:%d/%m/%Y} a {hoje:%d/%m/%Y}\n\n"
            "Nenhum estudo registrado nesse período."
        )

    horas = total_minutos // 60
    minutos = total_minutos % 60

    mensagem = (
        "📚 **Resumo dos seus estudos**\n\n"
        f"Período: {inicio_periodo:%d/%m/%Y} a {hoje:%d/%m/%Y}\n"
        f"Tempo total: **{horas}h {minutos}min**\n\n"
        "**Por matéria:**\n"
    )

    for materia, total in sorted(
        minutos_por_materia.items(),
        key=lambda item: item[1],
        reverse=True
    ):
        horas_materia = total // 60
        minutos_restantes = total % 60

        mensagem += (
            f"• **{materia}**: "
            f"{horas_materia}h {minutos_restantes}min\n"
        )

    mensagem += f"\nTotal de registros: {registros_validos}"

    return mensagem
