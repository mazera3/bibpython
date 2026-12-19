# repositories/leitor_repository.py
import sqlite3
from database.conexao import BancoDados
from models.leitor import Leitor


class LeitorRepository:

    def __init__(self):

        self.db = BancoDados()

    # Normalização
    def normalizar_nome(self, nome):

        return " ".join(nome.strip().split()).title()

    # metodo adicionar
    def adicionar(self, leitor: Leitor):

        leitor.nome = self.normalizar_nome(leitor.nome)

        try:
            with self.db.conectar() as conn:

                cursor = conn.execute(
                    """
                    INSERT INTO leitores (
                        nome,
                        matricula,
                        data
                    )
                    VALUES (?, ?, ?)
                    """,
                    (leitor.nome, leitor.matricula, leitor.data),
                )

                leitor.id = cursor.lastrowid

            return leitor

        except sqlite3.IntegrityError as erro:

            if "leitores.matricula" in str(erro):
                raise ValueError("Já existe um leitor cadastrado com esta matrícula.")

            raise

    # metodo listar
    def listar(self):

        with self.db.conectar() as conn:

            cursor = conn.execute("""
                SELECT
                    id,
                    nome,
                    matricula,
                    data
                FROM leitores
                ORDER BY id
            """)

            registros = cursor.fetchall()

        leitores = []

        for registro in registros:

            leitor = Leitor(
                id=registro[0],
                nome=registro[1],
                matricula=registro[2],
                data=registro[3] or "",
            )

            leitores.append(leitor)

        return leitores

    # metodo buscar
    def buscar(self, termo):

        with self.db.conectar() as conn:

            cursor = conn.execute(
                """
                SELECT
                    id,
                    nome,
                    matricula,
                    data
                FROM leitores
                WHERE nome LIKE ? OR matricula LIKE ?
                ORDER BY nome
                """,
                (f"%{termo}%", f"%{termo}%"),
            )

            registros = cursor.fetchall()

        leitores = []

        for registro in registros:

            leitor = Leitor(
                id=registro[0],
                nome=registro[1],
                matricula=registro[2],
                data=registro[3] or "",
            )

            leitores.append(leitor)

        return leitores

    # atualizar
    def atualizar(self, leitor: Leitor):

        leitor.nome = self.normalizar_nome(leitor.nome)

        with self.db.conectar() as conn:

            cursor = conn.execute(
                """
                UPDATE leitores
                SET
                    nome = ?,
                    matricula = ?,
                    data = ?
                WHERE id = ?
                """,
                (
                    leitor.nome,
                    leitor.matricula,
                    leitor.data,
                    leitor.id,
                ),
            )

            return cursor.rowcount > 0

    # metodo excluir
    def excluir(self, leitor_id):

        with self.db.conectar() as conn:

            cursor = conn.execute(
                """
                DELETE FROM leitores
                WHERE id = ?
                """,
                (leitor_id,),
            )

            return cursor.rowcount > 0
