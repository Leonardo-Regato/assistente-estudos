
import json
import time

from datetime import datetime
from pathlib import Path

from app.notificar_metas import main as verificar_metas
from app.notificar_resumo import main as enviar_resumo


INTERVALO_VERIFICACAO_METAS = 60 * 60
INTERVALO_CICLO = 60
INTERVALO_TENTATIVA_RESUMO = 15 * 60

DIRETORIO_PROJETO = Path(__file__).resolve().parents[1]

ARQUIVO_ESTADO = (
    DIRETORIO_PROJETO / "data" / "estado_resumo_semanal.json"
)


def carregar_estado() -> dict:
    if not ARQUIVO_ESTADO.exists():
        return {}

    try:
        estado = json.loads(
            ARQUIVO_ESTADO.read_text(encoding="utf-8")
        )

        if not isinstance(estado, dict):
            return {}

        return estado

    except (OSError, json.JSONDecodeError):
        return {}


def salvar_estado(estado: dict) -> None:
    ARQUIVO_ESTADO.parent.mkdir(parents=True, exist_ok=True)

    temporario = ARQUIVO_ESTADO.with_suffix(".tmp")

    temporario.write_text(
        json.dumps(estado, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    temporario.replace(ARQUIVO_ESTADO)


def verificar_horario_resumo(agora, estado):
    if agora.weekday() != 6 or agora.hour < 20:
        return False

    hoje = agora.date().isoformat()

    if estado.get("ultimo_envio") == hoje:
        return False

    print("\nEnviando resumo semanal...")

    try:
        enviado = enviar_resumo()

        if enviado:
            salvar_estado({"ultimo_envio": hoje})
            print("Resumo semanal registrado com sucesso.")
            return True

    except Exception as erro:
        print(f"Erro ao enviar resumo semanal: {erro}")

    return False


def executar():
    print("SpiderBot iniciado!")
    print("Verificação automática de metas ativada.")
    print("Resumo semanal programado para domingo às 20h.")

    ultimo_check_metas = 0
    ultima_tentativa_resumo = 0

    try:
        while True:
            agora = datetime.now()
            timestamp_atual = time.monotonic()

            # Verificação automática das metas.
            if (
                timestamp_atual - ultimo_check_metas
                >= INTERVALO_VERIFICACAO_METAS
            ):
                print("\nVerificando metas...")

                try:
                    verificar_metas()
                except Exception as erro:
                    print(f"Erro ao verificar metas: {erro}")

                ultimo_check_metas = timestamp_atual

            # Envio do resumo semanal.
            horario_resumo = (
                agora.weekday() == 6 and agora.hour >= 20
            )

            if (
                horario_resumo
                and timestamp_atual - ultima_tentativa_resumo
                >= INTERVALO_TENTATIVA_RESUMO
            ):
                estado = carregar_estado()

                verificar_horario_resumo(agora, estado)

                ultima_tentativa_resumo = timestamp_atual

            time.sleep(INTERVALO_CICLO)

    except KeyboardInterrupt:
        print("\nSpiderBot encerrado.")


if __name__ == "__main__":
    executar()
