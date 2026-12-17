# repositories/livro_repository.py
from database.conexao import BancoDados
from models.livro import Livro


class LivroRepository:

    def __init__(self):

        self.db = BancoDados()

    # Converte registro do banco em objeto Livro
    def _converter_registro(self, registro):

        return Livro(
            id=registro[0],
            titulo=registro[1],
            id_autor=registro[2],
            id_editora=registro[3],
            isbn=registro[4] or "",
            ano=registro[5] or "",
            codigo=registro[6] or "",
            sinopse=registro[7] or "",
            status=registro[8],
            autor_nome=registro[9],
            editora_nome=registro[10] or "",
        )

    # Consulta base com relacionamentos
    def _consulta_base(self):

        return """
            SELECT
                l.id,
                l.titulo,
                l.id_autor,
                l.id_editora,
                l.isbn,
                l.ano,
                l.codigo,
                l.sinopse,
                l.status,
                a.nome AS autor_nome,
                e.nome AS editora_nome

            FROM livros l

            INNER JOIN autores a
                ON a.id = l.id_autor

            LEFT JOIN editoras e
                ON e.id = l.id_editora
        """

    # Adicionar
    def adicionar(self, livro: Livro):

        with self.db.conectar() as conn:

            cursor = conn.execute(
                """
                INSERT INTO livros (
                    titulo,
                    id_autor,
                    id_editora,
                    isbn,
                    ano,
                    codigo,
                    sinopse,
                    status
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, 'Disponível')
                """,
                (
                    livro.titulo,
                    livro.id_autor,
                    livro.id_editora,
                    livro.isbn,
                    livro.ano,
                    livro.codigo,
                    livro.sinopse,
                ),
            )

            livro.id = cursor.lastrowid
            livro.status = "Disponível"

        return livro

    # Listar
    def listar(self):

        with self.db.conectar() as conn:

            cursor = conn.execute(self._consulta_base() + """
                    ORDER BY l.titulo
                """)

            registros = cursor.fetchall()

        return [self._converter_registro(registro) for registro in registros]

    # Buscar
    def buscar(self, termo):

        with self.db.conectar() as conn:

            cursor = conn.execute(
                self._consulta_base() + """
                    WHERE
                        l.titulo LIKE ?
                        OR a.nome LIKE ?
                        OR e.nome LIKE ?
                        OR l.isbn LIKE ?
                        OR l.codigo LIKE ?

                    ORDER BY l.titulo
                """,
                (
                    f"%{termo}%",
                    f"%{termo}%",
                    f"%{termo}%",
                    f"%{termo}%",
                    f"%{termo}%",
                ),
            )

            registros = cursor.fetchall()

        return [self._converter_registro(registro) for registro in registros]

    # Buscar por id
    def buscar_por_id(self, livro_id):

        with self.db.conectar() as conn:

            cursor = conn.execute(
                self._consulta_base() + """
                    WHERE l.id = ?
                """,
                (livro_id,),
            )

            registro = cursor.fetchone()

            if registro is None:
                return None

            return self._converter_registro(registro)

    # Atualizar
    def atualizar(self, livro: Livro):

        with self.db.conectar() as conn:

            cursor = conn.execute(
                """
                UPDATE livros
                SET
                    titulo = ?,
                    id_autor = ?,
                    id_editora = ?,
                    isbn = ?,
                    ano = ?,
                    codigo = ?,
                    sinopse = ?

                WHERE id = ?
                """,
                (
                    livro.titulo,
                    livro.id_autor,
                    livro.id_editora,
                    livro.isbn,
                    livro.ano,
                    livro.codigo,
                    livro.sinopse,
                    livro.id,
                ),
            )

            return cursor.rowcount > 0

    # Excluir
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

    # Estatísticas
    def obter_estatisticas(self):

        with self.db.conectar() as conn:

            cursor = conn.execute("""
                SELECT
                    COUNT(*) AS total,

                    SUM(CASE
                        WHEN status = 'Disponível' THEN 1
                        ELSE 0
                    END) AS disponiveis,

                    SUM(CASE
                        WHEN status = 'Emprestado' THEN 1
                        ELSE 0
                    END) AS emprestados

                FROM livros
            """)

            resultado = cursor.fetchone()

            total = resultado[0] or 0
            disponiveis = resultado[1] or 0
            emprestados = resultado[2] or 0

            percentual = (emprestados / total) * 100 if total > 0 else 0

            return {
                "total": total,
                "disponiveis": disponiveis,
                "emprestados": emprestados,
                "percentual_emprestados": round(percentual, 2),
            }
