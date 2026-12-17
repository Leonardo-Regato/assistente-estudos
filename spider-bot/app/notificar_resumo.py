
from app.services.resumo_estudos import gerar_resumo_estudos
from app.discord_webhook import enviar_mensagem


def main():
    mensagem = gerar_resumo_estudos()
    enviar_mensagem(mensagem)

    print("Resumo de estudos enviado ao Discord.")
    return True


if __name__ == "__main__":
    try:
        main()
    except Exception as erro:
        print(f"Não foi possível enviar o resumo: {erro}")
