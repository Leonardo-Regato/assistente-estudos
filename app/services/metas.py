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

def montar_meta_resposta(id, tipo, materia, minutos_meta, data_inicio, data_fim, progresso):
    percentual = calcular_percentual(progresso, minutos_meta)
    status = calcular_status(progresso, minutos_meta, data_fim)

    return MetaResposta(
    id=id,
    tipo=tipo,
    materia=materia,
    minutos_meta=minutos_meta,
    data_inicio=data_inicio,
    data_fim=data_fim,
    progresso_minutos=progresso,
    percentual=percentual,
    status=status

)


def criar_meta(tipo, materia, minutos_meta, data_inicio, data_fim):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO metas (tipo, materia, minutos_meta, data_inicio, data_fim)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id;
                """,
                (tipo, materia, minutos_meta, data_inicio, data_fim)
            )
            meta_id = cur.fetchone()[0]
    progresso = calcular_progresso(tipo, materia, data_inicio, data_fim)
    return montar_meta_resposta(meta_id, tipo, materia, minutos_meta, data_inicio, data_fim, progresso)

def listar_metas():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT 
                    metas.id,
                    metas.tipo,
                    metas.materia,
                    metas.minutos_meta,
                    metas.data_inicio,
                    metas.data_fim,
                    COALESCE(SUM(estudos.minutos), 0) AS progresso
                FROM metas
                LEFT JOIN estudos
                ON estudos.data BETWEEN metas.data_inicio AND metas.data_fim
                AND (
                        metas.tipo = 'geral'
                        OR LOWER(estudos.materia) = LOWER(metas.materia)
                    )
                GROUP BY metas.id, metas.tipo, metas.materia, metas.minutos_meta, metas.data_inicio, metas.data_fim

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
            registro[6]   
        )
        metas.append(meta)
    return metas
    