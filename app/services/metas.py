from app.database import get_connection
from datetime import date
from app.schemas import MetaResposta


def calcular_progresso(tipo, materia, data_inicio, data_fim):
        with get_connection() as conn:
            with conn.cursor() as cur:
                if tipo == "geral":
                    cur.execute(
                    """
                    SELECT COALESCE(SUM(minutos), 0)
                    FROM estudos
                    WHERE data BETWEEN %s AND %s
                    """,
                    (data_inicio, data_fim)
                )
                    progresso = cur.fetchone()[0]
                    return progresso 
            
                elif tipo == "materia":

                    cur.execute(
                        """
                        SELECT COALESCE(SUM(minutos), 0)
                        FROM estudos
                        WHERE LOWER(materia) = LOWER(%s)
                        AND data BETWEEN %s AND %s;
                        """,
                        (materia, data_inicio, data_fim)
                    )
                    progresso = cur.fetchone()[0]
                    return progresso

                else:
                    raise ValueError("O tipo não existe.")


def calcular_percentual(progresso, minutos_meta):
    percentual = (progresso / minutos_meta) * 100
    return percentual


def calcular_status(progresso, minutos_meta, data_fim):
    data_atual = date.today()
    if progresso >= minutos_meta:
        return "concluida"

    elif  data_atual > data_fim:
        return "vencida"

    else:
        return "em_andamento"

def montar_meta_resposta(id, tipo, nome, materia, minutos_meta, data_inicio, data_fim, progresso, arquivada):
    percentual = calcular_percentual(progresso, minutos_meta)
    status = calcular_status(progresso, minutos_meta, data_fim)

    return MetaResposta(
    id=id,
    tipo=tipo,
    nome=nome,
    materia=materia,
    minutos_meta=minutos_meta,
    data_inicio=data_inicio,
    data_fim=data_fim,
    progresso_minutos=progresso,
    percentual=percentual,
    status=status,
    arquivada=arquivada

)


def criar_meta(tipo, nome, materia, minutos_meta, data_inicio, data_fim):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO metas (tipo, nome, materia, minutos_meta, data_inicio, data_fim)
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING id;
                """,
                (tipo, nome, materia, minutos_meta, data_inicio, data_fim)
            )
            meta_id = cur.fetchone()[0]
    progresso = calcular_progresso(tipo, materia, data_inicio, data_fim)
    return montar_meta_resposta(meta_id, tipo, nome, materia, minutos_meta, data_inicio, data_fim, progresso, False)

def listar_metas():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT 
                    metas.id,
                    metas.tipo,
                    metas.nome,
                    metas.materia,
                    metas.minutos_meta,
                    metas.data_inicio,
                    metas.data_fim,
                    COALESCE(SUM(estudos.minutos), 0) AS progresso,
                    metas.arquivada
                FROM metas
                LEFT JOIN estudos
                ON estudos.data BETWEEN metas.data_inicio AND metas.data_fim
                AND (
                        metas.tipo = 'geral'
                        OR LOWER(estudos.materia) = LOWER(metas.materia)
                    )
                GROUP BY metas.id, metas.tipo, metas.nome, metas.materia, metas.minutos_meta, metas.data_inicio, metas.data_fim, metas.arquivada
                ORDER BY metas.id DESC;

                """
            )
            lista = cur.fetchall()
    metas = []
    for registro in lista:
        meta = montar_meta_resposta(
            registro[0], 
            registro[1],  
            registro[2],
            registro[3],  
            registro[4],  
            registro[5],
            registro[6],
            registro[7],
            registro[8]   
        )
        metas.append(meta)
    return metas


def atualizar_arquivamento(meta_id, arquivada):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE metas
                SET arquivada = %s
                WHERE id = %s
                RETURNING id;
                """,
                (arquivada, meta_id)
            )

            return cur.fetchone() is not None