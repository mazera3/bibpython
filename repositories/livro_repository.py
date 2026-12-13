from database.conexao import BancoDados
from models.livro import Livro


class LivroRepository:

    def __init__(self):

        self.db = BancoDados()

    # metodo adicionar
    def adicionar(self, livro: Livro):

        with self.db.conectar() as conn:

            cursor = conn.execute(
                """
                INSERT INTO livros (
                    titulo,
                    autor,
                    isbn,
                    ano,
                    status
                )
                VALUES (?, ?, ?, ?, ?)
            """,
                (livro.titulo, livro.autor, livro.isbn, livro.ano, livro.status),
            )

            livro.id = cursor.lastrowid

        return livro

    # metodo listar
    def listar(self):

        with self.db.conectar() as conn:

            cursor = conn.execute("""
                SELECT
                    id,
                    titulo,
                    autor,
                    isbn,
                    ano,
                    status
                FROM livros
                ORDER BY titulo
            """)

            registros = cursor.fetchall()

        livros = []

        for registro in registros:

            livro = Livro(
                id=registro[0],
                titulo=registro[1],
                autor=registro[2],
                isbn=registro[3] or "",
                ano=registro[4] or "",
                status=registro[5],
            )

            livros.append(livro)

        return livros

    # metodo buscar
    def buscar(self, termo):

        with self.db.conectar() as conn:

            cursor = conn.execute(
                """
                SELECT
                    id,
                    titulo,
                    autor,
                    isbn,
                    ano,
                    status
                FROM livros
                WHERE titulo LIKE ? OR autor LIKE ? OR isbn LIKE ?
                ORDER BY titulo
            """,
                (f"%{termo}%", f"%{termo}%", f"%{termo}%"),
            )

            registros = cursor.fetchall()

        livros = []

        for registro in registros:

            livro = Livro(
                id=registro[0],
                titulo=registro[1],
                autor=registro[2],
                isbn=registro[3] or "",
                ano=registro[4] or "",
                status=registro[5],
            )

            livros.append(livro)

        return livros

    # atualizar
    def atualizar(self, livro: Livro):

        with self.db.conectar() as conn:

            cursor = conn.execute(
                """
                UPDATE livros
                SET
                    titulo = ?,
                    autor = ?,
                    isbn = ?,
                    ano = ?,
                    status = ?
                WHERE id = ?
            """,
                (
                    livro.titulo,
                    livro.autor,
                    livro.isbn,
                    livro.ano,
                    livro.status,
                    livro.id,
                ),
            )

            return cursor.rowcount > 0

    # metodo excluir
    def excluir(self, livro_id):

        with self.db.conectar() as conn:

            cursor = conn.execute(
                """
                DELETE FROM livros
                WHERE id = ?
            """,
                (livro_id,),
            )

            return cursor.rowcount > 0

    # metodo status
    def alternar_status(self, livro_id):

        with self.db.conectar() as conn:

            cursor = conn.execute(
                """
                UPDATE livros
                SET status = CASE
                    WHEN status = 'Disponível' THEN 'Emprestado'
                    ELSE 'Disponível'
                END
                WHERE id = ?
            """,
                (livro_id,),
            )

            return cursor.rowcount > 0
