
import time

from app.notificar_metas import main


INTERVALO_VERIFICACAO = 60 * 60  # 1 hora


def executar():
    print("SpiderBot iniciado!")
    print("Verificação automática de metas ativada.")

    try:
        while True:
            print("\nVerificando metas...")

            try:
                main()
            except Exception as erro:
                print(f"Erro inesperado na verificação: {erro}")

            print("Próxima verificação em 1 hora.")
            time.sleep(INTERVALO_VERIFICACAO)

    except KeyboardInterrupt:
        print("\nSpiderBot encerrado.")


if __name__ == "__main__":
    executar()
