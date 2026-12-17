# repositories/autor_repository.py
from database.conexao import BancoDados
from models.autor import Autor


class AutorRepository:

    def __init__(self):
        self.db = BancoDados()

    # Adicionar
    def adicionar(self, autor: Autor):

        with self.db.conectar() as conn:

            cursor = conn.execute(
                """
                INSERT INTO autores (nome)
                VALUES (?)
                """,
                (autor.nome,),
            )

            autor.id = cursor.lastrowid

        return autor

    # Listar
    def listar(self):

        with self.db.conectar() as conn:

            registros = conn.execute("""
                SELECT id, nome
                FROM autores
                ORDER BY nome
            """).fetchall()

        return [Autor(id=registro[0], nome=registro[1]) for registro in registros]

    # Buscar
    def buscar(self, termo):

        with self.db.conectar() as conn:

            registros = conn.execute(
                """
                SELECT id, nome
                FROM autores
                WHERE nome LIKE ?
                ORDER BY nome
                """,
                (f"%{termo}%",),
            ).fetchall()

        return [Autor(id=registro[0], nome=registro[1]) for registro in registros]

    # Atualizar
    def atualizar(self, autor: Autor):

        with self.db.conectar() as conn:

            cursor = conn.execute(
                """
                UPDATE autores
                SET nome = ?
                WHERE id = ?
                """,
                (autor.nome, autor.id),
            )

            return cursor.rowcount > 0

    # Excluir
    def excluir(self, autor_id):

        with self.db.conectar() as conn:

            cursor = conn.execute(
                """
                DELETE FROM autores
                WHERE id = ?
                """,
                (autor_id,),
            )

            return cursor.rowcount > 0
