import sqlite3

from database.conexao import BancoDados
from models.livro import Livro


class LivroRepository:

    def __init__(self):

        self.db = BancoDados()

    # Normalização
    def normalizar_titulo(self, titulo):

        return " ".join(titulo.strip().split()).title()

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
            id_genero=registro[11],
            id_tipo=registro[12],
            genero_nome=registro[13] or "",
            tipo_nome=registro[14] or "",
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
                e.nome AS editora_nome,
                l.id_genero,
                l.id_tipo,
                g.nome AS genero_nome,
                t.nome AS tipo_nome

            FROM livros l

            LEFT JOIN autores a
                ON a.id = l.id_autor

            LEFT JOIN editoras e
                ON e.id = l.id_editora

            LEFT JOIN generos g
                ON g.id = l.id_genero

            LEFT JOIN tipos t
                ON t.id = l.id_tipo
        """

    # Adicionar
    def adicionar(self, livro: Livro):

        livro.titulo = self.normalizar_titulo(livro.titulo)

        try:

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
                        status,
                        id_genero,
                        id_tipo
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, 'Disponível', ?, ?)
                    """,
                    (
                        livro.titulo,
                        livro.id_autor,
                        livro.id_editora,
                        livro.isbn,
                        livro.ano,
                        livro.codigo,
                        livro.sinopse,
                        livro.id_genero,
                        livro.id_tipo,
                    ),
                )

                livro.id = cursor.lastrowid
                livro.status = "Disponível"

            return livro

        except sqlite3.IntegrityError as erro:

            if "livros.isbn" in str(erro):
                raise ValueError("Já existe um livro cadastrado com este ISBN.")

            raise

    # Listar
    def listar(self):

        with self.db.conectar() as conn:

            cursor = conn.execute(self._consulta_base() + """
                    ORDER BY l.id
                """)

            registros = cursor.fetchall()

        return [self._converter_registro(registro) for registro in registros]

    # Buscar
    def buscar(self, termo):

        with self.db.conectar() as conn:

            cursor = conn.execute(
                self._consulta_base() + """
                    WHERE
                        SEM_ACENTO(l.titulo) LIKE SEM_ACENTO(?)
                        OR SEM_ACENTO(a.nome) LIKE SEM_ACENTO(?)
                        OR SEM_ACENTO(e.nome) LIKE SEM_ACENTO(?)
                        OR SEM_ACENTO(l.isbn) LIKE SEM_ACENTO(?)
                        OR SEM_ACENTO(l.codigo) LIKE SEM_ACENTO(?)
                        OR SEM_ACENTO(g.nome) LIKE SEM_ACENTO(?)
                        OR SEM_ACENTO(t.nome) LIKE SEM_ACENTO(?)

                    ORDER BY l.titulo
                """,
                (f"%{termo}%",) * 7,
            )

            registros = cursor.fetchall()

        return [self._converter_registro(registro) for registro in registros]

    # Buscar por ID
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

        livro.titulo = self.normalizar_titulo(livro.titulo)

        try:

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
                        sinopse = ?,
                        id_genero = ?,
                        id_tipo = ?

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
                        livro.id_genero,
                        livro.id_tipo,
                        livro.id,
                    ),
                )

                return cursor.rowcount > 0

        except sqlite3.IntegrityError as erro:

            if "livros.isbn" in str(erro):
                raise ValueError("Já existe outro livro cadastrado com este ISBN.")

            raise

    # Excluir
    def excluir(self, livro_id):

        with self.db.conectar() as conn:

            # Verificar empréstimos ativos
            emprestimo_ativo = conn.execute(
                """
                SELECT id
                FROM emprestimos
                WHERE livro_id = ?
                AND data_devolucao IS NULL
                LIMIT 1
                """,
                (livro_id,),
            ).fetchone()

            if emprestimo_ativo:
                return False

            # Excluir empréstimos já devolvidos
            conn.execute(
                """
                DELETE FROM emprestimos
                WHERE livro_id = ?
                AND data_devolucao IS NOT NULL
                """,
                (livro_id,),
            )

            # Excluir exemplares do livro
            conn.execute(
                """
                DELETE FROM exemplares
                WHERE livro_id = ?
                """,
                (livro_id,),
            )

            # Excluir o livro
            cursor = conn.execute(
                """
                DELETE FROM livros
                WHERE id = ?
                """,
                (livro_id,),
            )

            return cursor.rowcount > 0

    # Estatísticas
    def contar_todos(self):

        with self.db.conectar() as conn:

            cursor = conn.execute("""
                SELECT COUNT(*) FROM livros
            """)

            return cursor.fetchone()[0]

    # Listar livros de forma paginada
    def listar_paginado(self, limite, deslocamento):

        with self.db.conectar() as conn:

            cursor = conn.execute(
                self._consulta_base() + """
                    ORDER BY l.id
                    LIMIT ? OFFSET ?
                """,
                (limite, deslocamento),
            )

            registros = cursor.fetchall()

        return [self._converter_registro(registro) for registro in registros]

    # Pesquisar livros de forma paginada
    def buscar_paginado(self, termo, limite, deslocamento):

        with self.db.conectar() as conn:

            cursor = conn.execute(
                self._consulta_base() + """
                    WHERE
                        SEM_ACENTO(l.titulo) LIKE SEM_ACENTO(?)
                        OR SEM_ACENTO(a.nome) LIKE SEM_ACENTO(?)
                        OR SEM_ACENTO(e.nome) LIKE SEM_ACENTO(?)
                        OR SEM_ACENTO(l.isbn) LIKE SEM_ACENTO(?)
                        OR SEM_ACENTO(l.codigo) LIKE SEM_ACENTO(?)
                        OR SEM_ACENTO(g.nome) LIKE SEM_ACENTO(?)
                        OR SEM_ACENTO(t.nome) LIKE SEM_ACENTO(?)
                    ORDER BY l.titulo
                    LIMIT ? OFFSET ?
                """,
                (f"%{termo}%",) * 7 + (limite, deslocamento),
            )

            registros = cursor.fetchall()

        return [self._converter_registro(registro) for registro in registros]

    # Contar resultados da pesquisa
    def contar_busca(self, termo):

        with self.db.conectar() as conn:

            cursor = conn.execute(
                f"""
                    SELECT COUNT(*)
                    FROM ({self._consulta_base()}
                        WHERE
                            SEM_ACENTO(l.titulo) LIKE SEM_ACENTO(?)
                            OR SEM_ACENTO(a.nome) LIKE SEM_ACENTO(?)
                            OR SEM_ACENTO(e.nome) LIKE SEM_ACENTO(?)
                            OR SEM_ACENTO(l.isbn) LIKE SEM_ACENTO(?)
                            OR SEM_ACENTO(l.codigo) LIKE SEM_ACENTO(?)
                            OR SEM_ACENTO(g.nome) LIKE SEM_ACENTO(?)
                            OR SEM_ACENTO(t.nome) LIKE SEM_ACENTO(?)
                    ) AS resultados
                """,
                (f"%{termo}%",) * 7,
            )

            return cursor.fetchone()[0]
