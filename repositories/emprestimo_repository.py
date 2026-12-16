from datetime import date

from database.conexao import BancoDados
from models.emprestimo import Emprestimo


class EmprestimoRepository:

    def __init__(self):

        self.db = BancoDados()

    # --------------------------------------------------
    # REGISTRAR EMPRÉSTIMO
    # --------------------------------------------------

    def adicionar(self, emprestimo: Emprestimo):

        with self.db.conectar() as conn:

            # Verificar se o livro existe e está disponível
            livro = conn.execute(
                """
                SELECT status
                FROM livros
                WHERE id = ?
                """,
                (emprestimo.livro_id,),
            ).fetchone()

            if not livro:
                raise ValueError("Livro não encontrado.")

            if livro[0] != "Disponível":
                raise ValueError("Este livro não está disponível.")

            # Verificar se o leitor existe
            leitor = conn.execute(
                """
                SELECT id
                FROM leitores
                WHERE id = ?
                """,
                (emprestimo.leitor_id,),
            ).fetchone()

            if not leitor:
                raise ValueError("Leitor não encontrado.")

            # Registrar empréstimo
            cursor = conn.execute(
                """
                INSERT INTO emprestimos (
                    livro_id,
                    leitor_id,
                    data_emprestimo,
                    data_prevista,
                    data_devolucao
                )
                VALUES (?, ?, ?, ?, NULL)
                """,
                (
                    emprestimo.livro_id,
                    emprestimo.leitor_id,
                    emprestimo.data_emprestimo,
                    emprestimo.data_prevista,
                ),
            )

            emprestimo.id = cursor.lastrowid

            # Atualizar status do livro
            conn.execute(
                """
                UPDATE livros
                SET status = 'Emprestado'
                WHERE id = ?
                """,
                (emprestimo.livro_id,),
            )

        return emprestimo

    # --------------------------------------------------
    # LISTAR EMPRÉSTIMOS
    # --------------------------------------------------

    def listar(self):

        with self.db.conectar() as conn:

            registros = conn.execute("""
                SELECT
                    e.id,
                    e.livro_id,
                    e.leitor_id,
                    e.data_emprestimo,
                    e.data_prevista,
                    e.data_devolucao,
                    l.titulo,
                    r.nome

                FROM emprestimos e

                INNER JOIN livros l
                    ON l.id = e.livro_id

                INNER JOIN leitores r
                    ON r.id = e.leitor_id

                ORDER BY e.id DESC
                """).fetchall()

        return self._converter_registros(registros)

    # --------------------------------------------------
    # LISTAR EMPRÉSTIMOS ATIVOS
    # --------------------------------------------------

    def listar_ativos(self):

        with self.db.conectar() as conn:

            registros = conn.execute("""
                SELECT
                    e.id,
                    e.livro_id,
                    e.leitor_id,
                    e.data_emprestimo,
                    e.data_prevista,
                    e.data_devolucao,
                    l.titulo,
                    r.nome

                FROM emprestimos e

                INNER JOIN livros l
                    ON l.id = e.livro_id

                INNER JOIN leitores r
                    ON r.id = e.leitor_id

                WHERE e.data_devolucao IS NULL

                ORDER BY e.data_prevista
                """).fetchall()

        return self._converter_registros(registros)

    # --------------------------------------------------
    # LISTAR EMPRÉSTIMOS ATRASADOS
    # --------------------------------------------------

    def listar_atrasados(self):

        hoje = date.today().isoformat()

        with self.db.conectar() as conn:

            registros = conn.execute(
                """
                SELECT
                    e.id,
                    e.livro_id,
                    e.leitor_id,
                    e.data_emprestimo,
                    e.data_prevista,
                    e.data_devolucao,
                    l.titulo,
                    r.nome

                FROM emprestimos e

                INNER JOIN livros l
                    ON l.id = e.livro_id

                INNER JOIN leitores r
                    ON r.id = e.leitor_id

                WHERE e.data_devolucao IS NULL
                AND e.data_prevista < ?

                ORDER BY e.data_prevista
                """,
                (hoje,),
            ).fetchall()

        return self._converter_registros(registros)

    # --------------------------------------------------
    # REGISTRAR DEVOLUÇÃO
    # --------------------------------------------------

    def registrar_devolucao(self, emprestimo_id):

        with self.db.conectar() as conn:

            emprestimo = conn.execute(
                """
                SELECT livro_id
                FROM emprestimos
                WHERE id = ?
                AND data_devolucao IS NULL
                """,
                (emprestimo_id,),
            ).fetchone()

            if not emprestimo:
                return False

            livro_id = emprestimo[0]

            # Registrar data da devolução
            conn.execute(
                """
                UPDATE emprestimos
                SET data_devolucao = ?
                WHERE id = ?
                """,
                (
                    date.today().isoformat(),
                    emprestimo_id,
                ),
            )

            # Liberar livro
            conn.execute(
                """
                UPDATE livros
                SET status = 'Disponível'
                WHERE id = ?
                """,
                (livro_id,),
            )

        return True

    # --------------------------------------------------
    # CONVERTER REGISTROS
    # --------------------------------------------------

    def _converter_registros(self, registros):

        emprestimos = []

        for registro in registros:

            emprestimo = Emprestimo(
                id=registro[0],
                livro_id=registro[1],
                leitor_id=registro[2],
                data_emprestimo=registro[3],
                data_prevista=registro[4],
                data_devolucao=registro[5],
                livro_titulo=registro[6],
                leitor_nome=registro[7],
            )

            emprestimos.append(emprestimo)

        return emprestimos
