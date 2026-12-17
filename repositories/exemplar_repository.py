from database.conexao import BancoDados
from models.exemplar import Exemplar


class ExemplarRepository:

    def __init__(self):
        self.banco = BancoDados(inicializar=False)

    def adicionar(self, exemplar):

        with self.banco.conectar() as conn:

            cursor = conn.execute(
                """
                INSERT INTO exemplares (
                    livro_id,
                    tombo,
                    status
                )
                VALUES (?, ?, ?)
                """,
                (
                    exemplar.livro_id,
                    exemplar.tombo,
                    exemplar.status,
                ),
            )

            return cursor.lastrowid

    def listar_por_livro(self, livro_id):

        with self.banco.conectar() as conn:

            registros = conn.execute(
                """
                SELECT
                    e.id,
                    e.livro_id,
                    e.tombo,
                    e.status,
                    l.titulo

                FROM exemplares e

                INNER JOIN livros l ON l.id = e.livro_id

                WHERE e.livro_id = ?

                ORDER BY e.tombo
                """,
                (livro_id,),
            ).fetchall()

            return [
                Exemplar(
                    id=registro[0],
                    livro_id=registro[1],
                    tombo=registro[2],
                    status=registro[3],
                    livro_titulo=registro[4],
                )
                for registro in registros
            ]

    def buscar(self, exemplar_id):

        with self.banco.conectar() as conn:

            registro = conn.execute(
                """
                SELECT
                    e.id,
                    e.livro_id,
                    e.tombo,
                    e.status,
                    l.titulo

                FROM exemplares e

                INNER JOIN livros l ON l.id = e.livro_id

                WHERE e.id = ?
                """,
                (exemplar_id,),
            ).fetchone()

            if registro is None:
                return None

            return Exemplar(
                id=registro[0],
                livro_id=registro[1],
                tombo=registro[2],
                status=registro[3],
                livro_titulo=registro[4],
            )

    def buscar_por_tombo(self, tombo):

        with self.banco.conectar() as conn:

            registro = conn.execute(
                """
                SELECT
                    e.id,
                    e.livro_id,
                    e.tombo,
                    e.status,
                    l.titulo

                FROM exemplares e

                INNER JOIN livros l ON l.id = e.livro_id

                WHERE e.tombo = ?
                """,
                (tombo,),
            ).fetchone()

            if registro is None:
                return None

            return Exemplar(
                id=registro[0],
                livro_id=registro[1],
                tombo=registro[2],
                status=registro[3],
                livro_titulo=registro[4],
            )

    def contar_por_livro(self, livro_id):

        with self.banco.conectar() as conn:

            registro = conn.execute(
                """
                SELECT
                    COUNT(*),
                    SUM(CASE WHEN status = 'Disponível' THEN 1 ELSE 0 END),
                    SUM(CASE WHEN status = 'Emprestado' THEN 1 ELSE 0 END),
                    SUM(CASE WHEN status = 'Danificado' THEN 1 ELSE 0 END)

                FROM exemplares

                WHERE livro_id = ?
                """,
                (livro_id,),
            ).fetchone()

            return {
                "total": registro[0] or 0,
                "disponiveis": registro[1] or 0,
                "emprestados": registro[2] or 0,
                "danificados": registro[3] or 0,
            }

    def atualizar_status(self, exemplar_id, status):

        with self.banco.conectar() as conn:

            cursor = conn.execute(
                """
                UPDATE exemplares
                SET status = ?
                WHERE id = ?
                """,
                (status, exemplar_id),
            )

            return cursor.rowcount > 0

    def excluir(self, exemplar_id):

        with self.banco.conectar() as conn:

            cursor = conn.execute(
                """
                DELETE FROM exemplares
                WHERE id = ?
                AND status != 'Emprestado'
                """,
                (exemplar_id,),
            )

            return cursor.rowcount > 0
