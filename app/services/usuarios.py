from app.database import get_connection
from app.security import hash_password, verify_password


def criar_usuario(nome: str, email: str, senha: str):
    senha_hash = hash_password(senha)

    with get_connection() as conn:
        with conn.cursor() as cur:
            # Serializa cadastros para garantir que apenas a primeira conta
            # receba os registros antigos que ainda não têm proprietário.
            cur.execute("SELECT pg_advisory_xact_lock(72819463)")
            cur.execute("SELECT id FROM usuarios WHERE email = %s", (email,))
            if cur.fetchone() is not None:
                return None

            cur.execute(
                """
                INSERT INTO usuarios (nome, email, senha_hash)
                VALUES (%s, %s, %s)
                RETURNING id, nome, email
                """,
                (nome, email, senha_hash),
            )
            usuario = cur.fetchone()

            cur.execute("SELECT COUNT(*) FROM usuarios")
            total_usuarios = cur.fetchone()[0]

            if total_usuarios == 1:
                cur.execute(
                    "UPDATE estudos SET usuario_id = %s WHERE usuario_id IS NULL",
                    (usuario[0],),
                )
                cur.execute(
                    "UPDATE metas SET usuario_id = %s WHERE usuario_id IS NULL",
                    (usuario[0],),
                )

    return {"id": usuario[0], "nome": usuario[1], "email": usuario[2]}


def autenticar_usuario(email: str, senha: str):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, nome, email, senha_hash FROM usuarios WHERE email = %s",
                (email,),
            )
            usuario = cur.fetchone()

    if usuario is None or not verify_password(senha, usuario[3]):
        return None

    return {"id": usuario[0], "nome": usuario[1], "email": usuario[2]}
