
import json
from pathlib import Path

from app.services.metas import listar_metas_ativas
from app.discord_webhook import enviar_mensagem


DIRETORIO_PROJETO = Path(__file__).resolve().parents[2]
ARQUIVO_ESTADO = (
    DIRETORIO_PROJETO / "data" / "estado_notificacoes_metas.json"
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


def formatar_meta(meta: dict) -> str:
    materia = meta.get("materia")
    nome = meta.get("nome")

    titulo = nome or (
        f"Meta de {materia}" if materia else "Meta geral"
    )

    progresso = meta.get("progresso_minutos", 0)
    alvo = meta.get("minutos_meta", 0)
    percentual = meta.get("percentual", 0)
    status = meta.get("status")

    if status == "concluida":
        situacao = "Meta concluída!"
    elif status == "vencida":
        situacao = "Meta vencida."
    else:
        situacao = "Meta em andamento."

    return (
        f"**{titulo}**\n"
        f"{situacao}\n"
        f"Progresso: {progresso}/{alvo} minutos ({percentual}%).\n"
        f"Prazo final: {meta.get('data_fim', 'não informado')}."
    )


def notificar_mudancas_de_metas() -> int:
    metas = listar_metas_ativas()
    estado_anterior = carregar_estado()

    estado_atual = {}
    metas_alteradas = []

    for meta in metas:
        if "id" not in meta:
            raise ValueError(
                "A API retornou uma meta sem identificador."
            )

        meta_id = str(meta["id"])

        assinatura = {
            "nome": meta.get("nome"),
            "materia": meta.get("materia"),
            "tipo": meta.get("tipo"),
            "status": meta.get("status"),
            "progresso_minutos": meta.get("progresso_minutos"),
            "percentual": meta.get("percentual"),
            "minutos_meta": meta.get("minutos_meta"),
            "data_fim": meta.get("data_fim")
        }

        estado_atual[meta_id] = assinatura

        if estado_anterior.get(meta_id) != assinatura:
            metas_alteradas.append(meta)

    if not metas_alteradas:
        print("Nenhuma mudança nas metas.")
        return 0

    mensagem = (
        "📚 **Atualização das suas metas de estudo**\n\n"
    )

    mensagem += "\n\n".join(
        formatar_meta(meta) for meta in metas_alteradas
    )

    # O estado só é atualizado depois do envio bem-sucedido.
    enviar_mensagem(mensagem)
    salvar_estado(estado_atual)

    print(f"Notificações enviadas: {len(metas_alteradas)}")

    return len(metas_alteradas)
