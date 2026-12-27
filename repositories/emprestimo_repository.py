# repositories/emprestimo_repository.py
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

            # Verificar se o exemplar existe e pertence ao livro
            exemplar = conn.execute(
                """
                SELECT id, status
                FROM exemplares
                WHERE id = ?
                AND livro_id = ?
                """,
                (emprestimo.exemplar_id, emprestimo.livro_id),
            ).fetchone()

            if not exemplar:
                raise ValueError("Exemplar não encontrado para este livro.")

            if exemplar[1] != "Disponível":
                raise ValueError("Este exemplar não está disponível.")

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

            #
            dados_historico = conn.execute(
                """
                SELECT
                    l.titulo,
                    ex.tombo,
                    r.nome
                FROM livros l
                INNER JOIN exemplares ex ON ex.livro_id = l.id
                INNER JOIN leitores r ON r.id = ?
                WHERE l.id = ?
                AND ex.id = ?
                """,
                (
                    emprestimo.leitor_id,
                    emprestimo.livro_id,
                    emprestimo.exemplar_id,
                ),
            ).fetchone()

            # Registrar empréstimo
            cursor = conn.execute(
                """
                INSERT INTO emprestimos (
                    livro_id,
                    leitor_id,
                    data_emprestimo,
                    data_prevista,
                    data_devolucao,
                    exemplar_id
                )
                VALUES (?, ?, ?, ?, NULL, ?)
                """,
                (
                    emprestimo.livro_id,
                    emprestimo.leitor_id,
                    emprestimo.data_emprestimo,
                    emprestimo.data_prevista,
                    emprestimo.exemplar_id,
                ),
            )

            emprestimo.id = cursor.lastrowid

            # Atualizar status do exemplar
            conn.execute(
                """
                UPDATE exemplares
                SET status = 'Emprestado'
                WHERE id = ?
                """,
                (emprestimo.exemplar_id,),
            )
            # Registra o empréstimo no histórico.
            conn.execute(
                """
                INSERT INTO historico_emprestimos (
                    titulo,
                    tombo,
                    leitor,
                    data_emprestimo
                )
                VALUES (?, ?, ?, ?)
                """,
                (
                    dados_historico[0],
                    dados_historico[1],
                    dados_historico[2],
                    emprestimo.data_emprestimo,
                ),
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
                    a.nome,
                    r.nome,
                    e.exemplar_id,
                    ex.tombo

                FROM emprestimos e

                INNER JOIN livros l
                    ON l.id = e.livro_id

                INNER JOIN autores a
                        ON a.id = l.id_autor
        
                INNER JOIN leitores r
                    ON r.id = e.leitor_id

                LEFT JOIN exemplares ex
                    ON ex.id = e.exemplar_id
    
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
                    a.nome,
                    r.nome,
                    e.exemplar_id,
                    ex.tombo

                FROM emprestimos e

                INNER JOIN livros l
                    ON l.id = e.livro_id

                INNER JOIN autores a
                        ON a.id = l.id_autor
        
                INNER JOIN leitores r
                    ON r.id = e.leitor_id

                LEFT JOIN exemplares ex
                    ON ex.id = e.exemplar_id
    
                WHERE e.data_devolucao IS NULL

                ORDER BY e.data_prevista
                """).fetchall()

        return self._converter_registros(registros)

    # LISTAR EMPRÉSTIMOS ATRASADOS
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
                    a.nome,
                    r.nome,
                    r.matricula,
                    e.exemplar_id,
                    ex.tombo

                FROM emprestimos e

                INNER JOIN livros l
                    ON l.id = e.livro_id

                INNER JOIN autores a
                        ON a.id = l.id_autor
        
                INNER JOIN leitores r
                    ON r.id = e.leitor_id

                LEFT JOIN exemplares ex
                    ON ex.id = e.exemplar_id
    
                WHERE e.data_devolucao IS NULL
                AND e.data_prevista < ?

                ORDER BY e.data_prevista
                """,
                (hoje,),
            ).fetchall()

        return self._converter_registros_atrasados(registros)

    # --------------------------------------------------
    # REGISTRAR DEVOLUÇÃO
    # --------------------------------------------------

    def registrar_devolucao(self, emprestimo_id):

        with self.db.conectar() as conn:

            emprestimo = conn.execute(
                """
                SELECT exemplar_id
                FROM emprestimos
                WHERE id = ?
                AND data_devolucao IS NULL
                """,
                (emprestimo_id,),
            ).fetchone()

            if not emprestimo:
                return False

            exemplar_id = emprestimo[0]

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

            # Liberar exemplar, se houver
            if exemplar_id is not None:

                conn.execute(
                    """
                    UPDATE exemplares
                    SET status = 'Disponível'
                    WHERE id = ?
                    """,
                    (exemplar_id,),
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
                livro_autor=registro[7],
                leitor_nome=registro[8],
                exemplar_id=registro[9],
                tombo=registro[10],
            )

            emprestimos.append(emprestimo)

        return emprestimos

    def _converter_registros_atrasados(self, registros):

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
                livro_autor=registro[7],
                leitor_nome=registro[8],
                leitor_matricula=registro[9],
                exemplar_id=registro[10],
                tombo=registro[11],
            )

            emprestimos.append(emprestimo)

        return emprestimos

    # Estatisticas
    def contar_ativos(self):

        with self.db.conectar() as conn:

            cursor = conn.execute("""
                SELECT COUNT(*)
                FROM emprestimos
                WHERE data_devolucao IS NULL
                AND exemplar_id IS NOT NULL
            """)

            return cursor.fetchone()[0]

    # --------------------------------------------------
    # EXCLUIR EMPRÉSTIMOS DEVOLVIDOS
    # --------------------------------------------------

    def excluir_devolvidos(self):

        with self.db.conectar() as conn:

            cursor = conn.execute("""
                DELETE FROM emprestimos
                WHERE data_devolucao IS NOT NULL
            """)

            return cursor.rowcount

    # Listar Historico
    def listar_historico(self):
        with self.db.conectar() as conn:
            registros = conn.execute("""
                SELECT
                    titulo,
                    tombo,
                    leitor,
                    data_emprestimo
                FROM historico_emprestimos
                ORDER BY data_emprestimo DESC, id DESC
            """).fetchall()

        return registros
