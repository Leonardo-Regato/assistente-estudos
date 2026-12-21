
from app.services.resumo_estudos import gerar_resumo_estudos
from app.discord_webhook import enviar_mensagem


def main() -> bool:
    """Gera e envia o resumo de estudos ao Discord."""

    mensagem = gerar_resumo_estudos()

    enviado = enviar_mensagem(mensagem)

    if not enviado:
        raise RuntimeError(
            "O Discord não confirmou o envio do resumo."
        )

    print("Resumo de estudos enviado ao Discord.")

    return True


if __name__ == "__main__":
    try:
        main()

    except Exception as erro:
        print(f"Não foi possível enviar o resumo: {erro}")
