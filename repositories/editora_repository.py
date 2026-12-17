# repositories/editora_repository.py
from database.conexao import BancoDados
from models.editora import Editora


class EditoraRepository:

    def __init__(self):
        self.db = BancoDados()

    # Adicionar
    def adicionar(self, editora: Editora):

        with self.db.conectar() as conn:

            cursor = conn.execute(
                """
                INSERT INTO editoras (nome)
                VALUES (?)
                """,
                (editora.nome,),
            )

            editora.id = cursor.lastrowid

        return editora

    # Listar
    def listar(self):

        with self.db.conectar() as conn:

            registros = conn.execute("""
                SELECT id, nome
                FROM editoras
                ORDER BY nome
            """).fetchall()

        return [Editora(id=registro[0], nome=registro[1]) for registro in registros]

    # Buscar por ID
    def buscar(self, editora_id):

        with self.db.conectar() as conn:

            registro = conn.execute(
                """
                SELECT id, nome
                FROM editoras
                WHERE id = ?
                """,
                (editora_id,),
            ).fetchone()

        if registro:
            return Editora(id=registro[0], nome=registro[1])

        return None

    # Buscar por nome
    def buscar_por_nome(self, termo):

        with self.db.conectar() as conn:

            registros = conn.execute(
                """
                SELECT id, nome
                FROM editoras
                WHERE nome LIKE ?
                ORDER BY nome
                """,
                (f"%{termo}%",),
            ).fetchall()

        return [Editora(id=registro[0], nome=registro[1]) for registro in registros]

    # Atualizar
    def atualizar(self, editora: Editora):

        with self.db.conectar() as conn:

            cursor = conn.execute(
                """
                UPDATE editoras
                SET nome = ?
                WHERE id = ?
                """,
                (editora.nome, editora.id),
            )

            return cursor.rowcount > 0

    # Excluir
    def excluir(self, editora_id):

        with self.db.conectar() as conn:

            cursor = conn.execute(
                """
                DELETE FROM editoras
                WHERE id = ?
                """,
                (editora_id,),
            )

            return cursor.rowcount > 0
