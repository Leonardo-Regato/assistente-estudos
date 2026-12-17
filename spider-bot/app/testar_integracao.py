from app.api_client import ErroIntegracaoAPI
from app.services.estudos import listar_estudos
from app.services.metas import listar_metas_ativas
from app.services.relatorios import relatorio_materias, relatorio_dias


def executar_teste():
    consultas = [
        ("Estudos", listar_estudos),
        ("Metas ativas", listar_metas_ativas),
        ("Relatório por matéria (7 dias)", lambda: relatorio_materias(7)),
        ("Relatório por dia (7 dias)", lambda: relatorio_dias(7)),
    ]

    for titulo, consulta in consultas:
        print(f"\n--- {titulo} ---")
        try:
            resultado = consulta()
            print(f"Consulta realizada. Registros recebidos: {len(resultado)}")
            for item in resultado[:5]:
                print(item)
        except (ErroIntegracaoAPI, ValueError) as erro:
            print(f"Falha: {erro}")


if __name__ == "__main__":
    executar_teste()
