from app.database import get_connection


def inserir_estudo(usuario_id, materia, minutos, observacao=None, data=None):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO estudos (usuario_id, materia, minutos, data, observacao)
                VALUES (%s, %s, %s, COALESCE(%s, CURRENT_DATE), %s)
                RETURNING id
                """,
                (usuario_id, materia, minutos, data, observacao),
            )
            novo_id = cur.fetchone()[0]
    return novo_id


def listar_estudos(usuario_id):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, materia, minutos, data, observacao
                FROM estudos
                WHERE usuario_id = %s
                ORDER BY data DESC, id DESC
                """,
                (usuario_id,),
            )
            return cur.fetchall()


def total_por_materia(usuario_id, dias=7):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT LOWER(materia), SUM(minutos)
                FROM estudos
                WHERE usuario_id = %s
                  AND data >= CURRENT_DATE - (%s - 1)
                GROUP BY LOWER(materia)
                ORDER BY SUM(minutos) DESC
                """,
                (usuario_id, dias),
            )
            return cur.fetchall()


def total_por_dia(usuario_id, dias=7):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT data, SUM(minutos)
                FROM estudos
                WHERE usuario_id = %s
                  AND data >= CURRENT_DATE - (%s - 1)
                GROUP BY data
                ORDER BY data
                """,
                (usuario_id, dias),
            )
            return cur.fetchall()


def excluir_estudo(usuario_id, estudo_id):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                DELETE FROM estudos
                WHERE id = %s AND usuario_id = %s
                RETURNING id
                """,
                (estudo_id, usuario_id),
            )
            return cur.fetchone() is not None
