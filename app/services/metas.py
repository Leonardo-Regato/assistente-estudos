from datetime import date

from app.database import get_connection
from app.schemas import MetaResposta


def calcular_percentual(progresso, minutos_meta):
    return (progresso / minutos_meta) * 100


def calcular_status(progresso, minutos_meta, data_fim):
    if progresso >= minutos_meta:
        return "concluida"
    if date.today() > data_fim:
        return "vencida"
    return "em_andamento"


def montar_meta_resposta(
    meta_id, tipo, nome, materia, minutos_meta,
    data_inicio, data_fim, progresso, arquivada
):
    return MetaResposta(
        id=meta_id,
        tipo=tipo,
        nome=nome,
        materia=materia,
        minutos_meta=minutos_meta,
        data_inicio=data_inicio,
        data_fim=data_fim,
        progresso_minutos=progresso,
        percentual=calcular_percentual(progresso, minutos_meta),
        status=calcular_status(progresso, minutos_meta, data_fim),
        arquivada=arquivada,
    )


def criar_meta(usuario_id, tipo, nome, materia, minutos_meta, data_inicio, data_fim):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO metas (
                    usuario_id, tipo, nome, materia, minutos_meta,
                    data_inicio, data_fim
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                RETURNING id
                """,
                (usuario_id, tipo, nome, materia, minutos_meta, data_inicio, data_fim),
            )
            meta_id = cur.fetchone()[0]

            cur.execute(
                """
                SELECT COALESCE(SUM(minutos), 0)
                FROM estudos
                WHERE usuario_id = %s
                  AND data BETWEEN %s AND %s
                  AND (%s = 'geral' OR LOWER(materia) = LOWER(%s))
                """,
                (usuario_id, data_inicio, data_fim, tipo, materia),
            )
            progresso = cur.fetchone()[0]

    return montar_meta_resposta(
        meta_id, tipo, nome, materia, minutos_meta,
        data_inicio, data_fim, progresso, False
    )


def listar_metas(usuario_id):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT
                    metas.id, metas.tipo, metas.nome, metas.materia,
                    metas.minutos_meta, metas.data_inicio, metas.data_fim,
                    COALESCE(SUM(estudos.minutos), 0) AS progresso,
                    metas.arquivada
                FROM metas
                LEFT JOIN estudos
                    ON estudos.usuario_id = metas.usuario_id
                   AND estudos.data BETWEEN metas.data_inicio AND metas.data_fim
                   AND (
                       metas.tipo = 'geral'
                       OR LOWER(estudos.materia) = LOWER(metas.materia)
                   )
                WHERE metas.usuario_id = %s
                GROUP BY metas.id
                ORDER BY metas.id DESC
                """,
                (usuario_id,),
            )
            registros = cur.fetchall()

    return [
        montar_meta_resposta(
            r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7], r[8]
        )
        for r in registros
    ]


def atualizar_arquivamento(usuario_id, meta_id, arquivada):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE metas
                SET arquivada = %s
                WHERE id = %s AND usuario_id = %s
                RETURNING id
                """,
                (arquivada, meta_id, usuario_id),
            )
            return cur.fetchone() is not None
