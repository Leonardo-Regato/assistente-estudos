
from app.api_client import ErroIntegracaoAPI
from app.services.estudos import listar_estudos
from app.services.metas import listar_metas_ativas
from app.services.relatorios import relatorio_materias, relatorio_dias


def executar_teste() -> bool:
    """Testa a comunicação do SpiderBot com a API."""

    consultas = [
        ("Estudos", listar_estudos),
        ("Metas ativas", listar_metas_ativas),
        ("Relatório por matéria (7 dias)", lambda: relatorio_materias(7)),
        ("Relatório por dia (7 dias)", lambda: relatorio_dias(7)),
    ]

    todas_aprovadas = True

    for titulo, consulta in consultas:
        print(f"\n--- {titulo} ---")

        try:
            resultado = consulta()

            print(
                f"Consulta realizada. "
                f"Registros recebidos: {len(resultado)}"
            )

            for item in resultado[:5]:
                print(item)

        except (ErroIntegracaoAPI, ValueError) as erro:
            print(f"Falha: {erro}")
            todas_aprovadas = False

        except Exception as erro:
            print(f"Erro inesperado: {erro}")
            todas_aprovadas = False

    if todas_aprovadas:
        print("\nTodas as consultas foram executadas com sucesso.")
    else:
        print("\nUma ou mais consultas apresentaram falhas.")

    return todas_aprovadas


if __name__ == "__main__":
    executar_teste()
