import sqlite3

from database.conexao import BancoDados
from models.tipo import Tipo


class TipoRepository:

    def __init__(self):
        self.db = BancoDados()

    # Normalização
    def normalizar_nome(self, nome):
        return " ".join(nome.strip().split()).title()

    # Adicionar
    def adicionar(self, tipo: Tipo):

        tipo.nome = self.normalizar_nome(tipo.nome)

        try:
            with self.db.conectar() as conn:

                cursor = conn.execute(
                    """
                    INSERT INTO tipos (nome)
                    VALUES (?)
                    """,
                    (tipo.nome,),
                )

                tipo.id = cursor.lastrowid

            return tipo

        except sqlite3.IntegrityError as erro:

            if "tipos.nome" in str(erro):
                raise ValueError("Já existe um tipo cadastrado com este nome.")

            raise

    # Listar
    def listar(self):

        with self.db.conectar() as conn:

            registros = conn.execute("""
                SELECT id, nome
                FROM tipos
                ORDER BY id
            """).fetchall()

        return [Tipo(id=registro[0], nome=registro[1]) for registro in registros]

    # Buscar por ID
    def buscar(self, tipo_id):

        with self.db.conectar() as conn:

            registro = conn.execute(
                """
                SELECT id, nome
                FROM tipos
                WHERE id = ?
                """,
                (tipo_id,),
            ).fetchone()

        if registro:
            return Tipo(id=registro[0], nome=registro[1])

        return None

    # Buscar por nome
    def buscar_por_nome(self, termo):

        with self.db.conectar() as conn:

            registros = conn.execute(
                """
                SELECT id, nome
                FROM tipos
                WHERE SEM_ACENTO(nome) LIKE SEM_ACENTO(?)
                ORDER BY nome
                """,
                (f"%{termo}%",),
            ).fetchall()

        return [Tipo(id=registro[0], nome=registro[1]) for registro in registros]

    # Atualizar
    def atualizar(self, tipo: Tipo):

        tipo.nome = self.normalizar_nome(tipo.nome)

        try:
            with self.db.conectar() as conn:

                cursor = conn.execute(
                    """
                    UPDATE tipos
                    SET nome = ?
                    WHERE id = ?
                    """,
                    (tipo.nome, tipo.id),
                )

                return cursor.rowcount > 0

        except sqlite3.IntegrityError as erro:

            if "tipos.nome" in str(erro):
                raise ValueError("Já existe outro tipo cadastrado com este nome.")

            raise

    # Excluir
    def excluir(self, tipo_id):

        with self.db.conectar() as conn:

            cursor = conn.execute(
                """
                DELETE FROM tipos
                WHERE id = ?
                """,
                (tipo_id,),
            )

            return cursor.rowcount > 0

    # Estatísticas
    def contar_todos(self):

        with self.db.conectar() as conn:
            cursor = conn.execute("SELECT COUNT(*) FROM tipos")
            return cursor.fetchone()[0]
