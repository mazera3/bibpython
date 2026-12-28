# repositories/editora_repository.py
import sqlite3
from database.conexao import BancoDados
from models.editora import Editora


class EditoraRepository:

    def __init__(self):
        self.db = BancoDados()

    # Normalização
    def normalizar_nome(self, nome):

        return " ".join(nome.strip().split()).title()

    # Adicionar
    def adicionar(self, editora: Editora):

        editora.nome = self.normalizar_nome(editora.nome)

        try:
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

        except sqlite3.IntegrityError as erro:

            if "editoras.nome" in str(erro):
                raise ValueError("Já existe uma editora cadastrada com este nome.")

            raise

    # Listar
    def listar(self):

        with self.db.conectar() as conn:

            registros = conn.execute("""
                SELECT id, nome
                FROM editoras
                ORDER BY id
            """).fetchall()

        return [Editora(id=registro[0], nome=registro[1]) for registro in registros]

    # Listar editoras de forma paginada
    def listar_paginado(self, limite, deslocamento):

        with self.db.conectar() as conn:

            registros = conn.execute(
                """
                SELECT id, nome
                FROM editoras
                ORDER BY nome
                LIMIT ? OFFSET ?
                """,
                (limite, deslocamento),
            ).fetchall()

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
                WHERE SEM_ACENTO(nome) LIKE SEM_ACENTO(?)
                ORDER BY nome
                """,
                (f"%{termo}%",),
            ).fetchall()

        return [Editora(id=registro[0], nome=registro[1]) for registro in registros]

    # Pesquisar editoras de forma paginada
    def buscar_paginado(self, termo, limite, deslocamento):

        with self.db.conectar() as conn:

            registros = conn.execute(
                """
                SELECT id, nome
                FROM editoras
                WHERE SEM_ACENTO(nome) LIKE SEM_ACENTO(?)
                ORDER BY nome
                LIMIT ? OFFSET ?
                """,
                (f"%{termo}%", limite, deslocamento),
            ).fetchall()

        return [Editora(id=registro[0], nome=registro[1]) for registro in registros]

    # Atualizar
    def atualizar(self, editora: Editora):

        editora.nome = self.normalizar_nome(editora.nome)

        try:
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

        except sqlite3.IntegrityError as erro:

            if "editoras.nome" in str(erro):
                raise ValueError("Já existe outra editora cadastrada com este nome.")

            raise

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

    # Estatisticas
    def contar_todas(self):
        with self.db.conectar() as conn:
            cursor = conn.execute("SELECT COUNT(*) FROM editoras")
            return cursor.fetchone()[0]

    # Contar resultados da pesquisa
    def contar_busca(self, termo):

        with self.db.conectar() as conn:

            cursor = conn.execute(
                """
                SELECT COUNT(*)
                FROM editoras
                WHERE SEM_ACENTO(nome) LIKE SEM_ACENTO(?)
                """,
                (f"%{termo}%",),
            )

            return cursor.fetchone()[0]
