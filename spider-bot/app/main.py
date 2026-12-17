
from app.discord_webhook import enviar_mensagem


def main():
    try:
        enviar_mensagem("SpiderBot está online! 🕷️")

        print("Mensagem enviada com sucesso!")

    except (RuntimeError, ValueError) as erro:
        print(f"Erro no SpiderBot: {erro}")


if __name__ == "__main__":
    main()
