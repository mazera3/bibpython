import sqlite3

from database.conexao import BancoDados
from models.genero import Genero


class GeneroRepository:

    def __init__(self):
        self.db = BancoDados()

    # Normalização
    def normalizar_nome(self, nome):
        return " ".join(nome.strip().split()).title()

    # Adicionar
    def adicionar(self, genero: Genero):

        genero.nome = self.normalizar_nome(genero.nome)

        try:
            with self.db.conectar() as conn:

                cursor = conn.execute(
                    """
                    INSERT INTO generos (nome)
                    VALUES (?)
                    """,
                    (genero.nome,),
                )

                genero.id = cursor.lastrowid

            return genero

        except sqlite3.IntegrityError as erro:

            if "generos.nome" in str(erro):
                raise ValueError("Já existe um gênero cadastrado com este nome.")

            raise

    # Listar
    def listar(self):

        with self.db.conectar() as conn:

            registros = conn.execute("""
                SELECT id, nome
                FROM generos
                ORDER BY id
            """).fetchall()

        return [Genero(id=registro[0], nome=registro[1]) for registro in registros]

    # Buscar por ID
    def buscar(self, genero_id):

        with self.db.conectar() as conn:

            registro = conn.execute(
                """
                SELECT id, nome
                FROM generos
                WHERE id = ?
                """,
                (genero_id,),
            ).fetchone()

        if registro:
            return Genero(id=registro[0], nome=registro[1])

        return None

    # Buscar por nome
    def buscar_por_nome(self, termo):

        with self.db.conectar() as conn:

            registros = conn.execute(
                """
                SELECT id, nome
                FROM generos
                WHERE nome LIKE ?
                ORDER BY nome
                """,
                (f"%{termo}%",),
            ).fetchall()

        return [Genero(id=registro[0], nome=registro[1]) for registro in registros]

    # Atualizar
    def atualizar(self, genero: Genero):

        genero.nome = self.normalizar_nome(genero.nome)

        try:
            with self.db.conectar() as conn:

                cursor = conn.execute(
                    """
                    UPDATE generos
                    SET nome = ?
                    WHERE id = ?
                    """,
                    (genero.nome, genero.id),
                )

                return cursor.rowcount > 0

        except sqlite3.IntegrityError as erro:

            if "generos.nome" in str(erro):
                raise ValueError("Já existe outro gênero cadastrado com este nome.")

            raise

    # Excluir
    def excluir(self, genero_id):

        with self.db.conectar() as conn:

            cursor = conn.execute(
                """
                DELETE FROM generos
                WHERE id = ?
                """,
                (genero_id,),
            )

            return cursor.rowcount > 0

    # Estatísticas
    def contar_todos(self):

        with self.db.conectar() as conn:
            cursor = conn.execute("SELECT COUNT(*) FROM generos")
            return cursor.fetchone()[0]
