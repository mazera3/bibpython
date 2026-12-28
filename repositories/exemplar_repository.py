# repositories/exemplar_repository.py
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

                    CASE
                        WHEN EXISTS (
                            SELECT 1
                            FROM emprestimos emp
                            WHERE emp.exemplar_id = e.id
                            AND emp.data_devolucao IS NULL
                            AND emp.data_prevista < date('now', 'localtime')
                        )
                        THEN 'Atrasado'
                        ELSE e.status
                    END AS status,

                    l.titulo

                FROM exemplares e

                INNER JOIN livros l
                    ON l.id = e.livro_id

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
                
                WHERE e.tombo COLLATE NOCASE = ?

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

    # Excluir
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

    # Estatisticas
    def contar_todos(self):
        with self.banco.conectar() as conn:
            cursor = conn.execute("SELECT COUNT(*) FROM exemplares")
            return cursor.fetchone()[0]

    # lista todos
    def listar(self):

        with self.banco.conectar() as conn:

            registros = conn.execute("""
                SELECT
                    e.id,
                    e.livro_id,
                    e.tombo,

                    CASE
                        WHEN EXISTS (
                            SELECT 1
                            FROM emprestimos emp
                            WHERE emp.exemplar_id = e.id
                            AND emp.data_devolucao IS NULL
                            AND emp.data_prevista < date('now', 'localtime')
                        )
                        THEN 'Atrasado'
                        ELSE e.status
                    END AS status,

                    l.titulo,
                    a.nome AS autor_nome,
                    ed.nome AS editora_nome

                FROM exemplares e

                INNER JOIN livros l
                    ON l.id = e.livro_id

                INNER JOIN autores a
                    ON a.id = l.id_autor

                LEFT JOIN editoras ed
                    ON ed.id = l.id_editora

                ORDER BY e.tombo, l.titulo
            """).fetchall()

            return [
                {
                    "id": registro[0],
                    "livro_id": registro[1],
                    "tombo": registro[2],
                    "status": registro[3],
                    "livro_titulo": registro[4],
                    "autor_nome": registro[5],
                    "editora_nome": registro[6] or "",
                }
                for registro in registros
            ]

    # Listar exemplares de forma paginada
    def listar_paginado(self, limite, deslocamento):

        with self.banco.conectar() as conn:

            registros = conn.execute(
                """
                SELECT
                    e.id,
                    e.livro_id,
                    e.tombo,
                    e.status,
                    l.titulo,
                    a.nome AS autor_nome,
                    ed.nome AS editora_nome

                FROM exemplares e

                INNER JOIN livros l
                    ON l.id = e.livro_id

                INNER JOIN autores a
                    ON a.id = l.id_autor

                LEFT JOIN editoras ed
                    ON ed.id = l.id_editora

                ORDER BY e.tombo, l.titulo
                LIMIT ? OFFSET ?
                """,
                (limite, deslocamento),
            ).fetchall()

            return [
                {
                    "id": registro[0],
                    "livro_id": registro[1],
                    "tombo": registro[2],
                    "status": registro[3],
                    "livro_titulo": registro[4],
                    "autor_nome": registro[5],
                    "editora_nome": registro[6] or "",
                }
                for registro in registros
            ]

    # Buscar lista de tombos
    def buscar_varios_por_tombo(self, tombos):

        if not tombos:
            return []

        placeholders = ",".join("?" for _ in tombos)

        with self.banco.conectar() as conn:

            registros = conn.execute(
                f"""
                SELECT
                    e.id,
                    e.livro_id,
                    e.tombo,
                    e.status,
                    l.titulo AS livro_titulo,
                    a.nome AS autor_nome

                FROM exemplares e

                INNER JOIN livros l
                    ON l.id = e.livro_id

                INNER JOIN autores a
                    ON a.id = l.id_autor

                WHERE e.tombo IN ({placeholders})

                ORDER BY e.tombo
            """,
                tombos,
            ).fetchall()

            return [
                {
                    "id": r[0],
                    "livro_id": r[1],
                    "tombo": r[2],
                    "status": r[3],
                    "livro_titulo": r[4],
                    "autor_nome": r[5],
                }
                for r in registros
            ]

    # Buscar exemplares por intervalo
    def buscar_por_intervalo(self, inicial, final):

        import re

        inicial = str(inicial).strip().upper()
        final = str(final).strip().upper()

        padrao = r"^(.+?)(\d{3})$"

        resultado_inicial = re.fullmatch(padrao, inicial)
        resultado_final = re.fullmatch(padrao, final)

        if not resultado_inicial or not resultado_final:
            raise ValueError("Os tombos devem seguir o formato código + três dígitos.")

        codigo_inicial = resultado_inicial.group(1)
        codigo_final = resultado_final.group(1)

        if codigo_inicial != codigo_final:
            raise ValueError("O intervalo deve pertencer ao mesmo código de livro.")

        if inicial > final:
            raise ValueError("O tombo inicial não pode ser maior que o tombo final.")

        with self.banco.conectar() as conn:

            registros = conn.execute(
                """
                SELECT
                    e.id,
                    e.livro_id,
                    e.tombo,
                    e.status,
                    l.titulo AS livro_titulo,
                    a.nome AS autor_nome

                FROM exemplares e

                INNER JOIN livros l
                    ON l.id = e.livro_id

                INNER JOIN autores a
                    ON a.id = l.id_autor

                WHERE e.tombo BETWEEN ? AND ?

                ORDER BY e.tombo
            """,
                (inicial, final),
            ).fetchall()

            return [
                {
                    "id": r[0],
                    "livro_id": r[1],
                    "tombo": r[2],
                    "status": r[3],
                    "livro_titulo": r[4],
                    "autor_nome": r[5],
                }
                for r in registros
            ]

    # Atualizar tombo
    def atualizar_tombo(self, exemplar_id, novo_tombo):

        with self.banco.conectar() as conn:

            cursor = conn.execute(
                """
                UPDATE exemplares
                SET tombo = ?
                WHERE id = ?
                AND NOT EXISTS (
                    SELECT 1
                    FROM exemplares
                    WHERE tombo = ? COLLATE NOCASE
                    AND id != ?
                )
                """,
                (
                    novo_tombo,
                    exemplar_id,
                    novo_tombo,
                    exemplar_id,
                ),
            )

            return cursor.rowcount > 0
