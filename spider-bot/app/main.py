
from app.discord_webhook import enviar_mensagem


def main() -> bool:
    """Envia uma mensagem informando que o SpiderBot está online."""

    mensagem = "🕷️ SpiderBot está online!"

    try:
        enviado = enviar_mensagem(mensagem)

        if not enviado:
            raise RuntimeError(
                "O Discord não confirmou o envio da mensagem."
            )

        print("SpiderBot conectado ao Discord com sucesso!")

        return True

    except (RuntimeError, ValueError) as erro:
        print(f"Erro no SpiderBot: {erro}")
        return False


if __name__ == "__main__":
    main()
