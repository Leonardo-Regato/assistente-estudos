
from app.api_client import ErroIntegracaoAPI
from app.services.notificacoes_metas import notificar_mudancas_de_metas


def main() -> int:
    """Verifica alterações nas metas e envia notificações ao Discord."""

    try:
        return notificar_mudancas_de_metas()

    except (ErroIntegracaoAPI, RuntimeError, ValueError) as erro:
        print(f"Não foi possível verificar as metas: {erro}")
        return 0


if __name__ == "__main__":
    main()
