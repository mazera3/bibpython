# repositories/autor_repository.py
import sqlite3
from database.conexao import BancoDados
from models.autor import Autor


class AutorRepository:

    def __init__(self):
        self.db = BancoDados()

    # Normalização
    def normalizar_nome(self, nome):

        return " ".join(nome.strip().split()).title()

    # Adicionar
    def adicionar(self, autor: Autor):

        autor.nome = self.normalizar_nome(autor.nome)

        try:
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

        except sqlite3.IntegrityError as erro:

            if "autores.nome" in str(erro):
                raise ValueError("Já existe um autor cadastrado com este nome.")

            raise

    # Listar
    def listar(self):

        with self.db.conectar() as conn:

            registros = conn.execute("""
                SELECT id, nome
                FROM autores
                ORDER BY id
            """).fetchall()

        return [Autor(id=registro[0], nome=registro[1]) for registro in registros]

    # Listar autores de forma paginada
    def listar_paginado(self, limite, deslocamento):

        with self.db.conectar() as conn:

            registros = conn.execute(
                """
                SELECT id, nome
                FROM autores
                ORDER BY nome
                LIMIT ? OFFSET ?
                """,
                (limite, deslocamento),
            ).fetchall()

        return [Autor(id=registro[0], nome=registro[1]) for registro in registros]

    # Buscar
    def buscar(self, termo):

        with self.db.conectar() as conn:

            registros = conn.execute(
                """
                SELECT id, nome
                FROM autores
                WHERE SEM_ACENTO(nome) LIKE SEM_ACENTO(?)
                ORDER BY nome
                """,
                (f"%{termo}%",),
            ).fetchall()

        return [Autor(id=registro[0], nome=registro[1]) for registro in registros]

    # Pesquisar autores de forma paginada
    def buscar_paginado(self, termo, limite, deslocamento):

        with self.db.conectar() as conn:

            registros = conn.execute(
                """
                SELECT id, nome
                FROM autores
                WHERE SEM_ACENTO(nome) LIKE SEM_ACENTO(?)
                ORDER BY nome
                LIMIT ? OFFSET ?
                """,
                (f"%{termo}%", limite, deslocamento),
            ).fetchall()

        return [Autor(id=registro[0], nome=registro[1]) for registro in registros]

    # Contar resultados da pesquisa
    def contar_busca(self, termo):

        with self.db.conectar() as conn:

            cursor = conn.execute(
                """
                SELECT COUNT(*)
                FROM autores
                WHERE SEM_ACENTO(nome) LIKE SEM_ACENTO(?)
                """,
                (f"%{termo}%",),
            )

            return cursor.fetchone()[0]

    # Atualizar
    def atualizar(self, autor: Autor):

        autor.nome = self.normalizar_nome(autor.nome)

        try:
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

        except sqlite3.IntegrityError as erro:

            if "autores.nome" in str(erro):
                raise ValueError("Já existe outro autor cadastrado com este nome.")

            raise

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

    # Estatisticas
    def contar_todos(self):
        with self.db.conectar() as conn:
            cursor = conn.execute("SELECT COUNT(*) FROM autores")
            return cursor.fetchone()[0]
