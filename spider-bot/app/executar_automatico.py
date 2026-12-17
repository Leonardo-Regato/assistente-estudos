
import json
import time

from datetime import datetime
from pathlib import Path

from app.notificar_metas import main as verificar_metas
from app.notificar_resumo import main as enviar_resumo


INTERVALO_VERIFICACAO_METAS = 60 * 60
INTERVALO_CICLO = 60

ARQUIVO_ESTADO = Path("data/estado_resumo_semanal.json")


def carregar_estado():
    if not ARQUIVO_ESTADO.exists():
        return {}

    try:
        return json.loads(
            ARQUIVO_ESTADO.read_text(encoding="utf-8")
        )
    except (OSError, json.JSONDecodeError):
        return {}


def salvar_estado(estado):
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

    try:
        while True:
            agora = datetime.now()
            timestamp_atual = time.monotonic()

            if timestamp_atual - ultimo_check_metas >= INTERVALO_VERIFICACAO_METAS:
                print("\nVerificando metas...")

                try:
                    verificar_metas()
                except Exception as erro:
                    print(f"Erro ao verificar metas: {erro}")

                ultimo_check_metas = timestamp_atual

            estado = carregar_estado()
            verificar_horario_resumo(agora, estado)

            time.sleep(INTERVALO_CICLO)

    except KeyboardInterrupt:
        print("\nSpiderBot encerrado.")


if __name__ == "__main__":
    executar()
