# repositories/leitor_repository.py
import sqlite3
import re
from database.conexao import BancoDados
from models.leitor import Leitor
from utils.constantes import OPCOES_SEXO, TIPOS_LEITOR


class LeitorRepository:

    def __init__(self):
        self.db = BancoDados()

    # Normalização
    def normalizar_nome(self, nome):
        return " ".join(nome.strip().split()).title()

    # Validação
    def validar_dados(self, leitor):

        if leitor.sexo and leitor.sexo not in OPCOES_SEXO:
            raise ValueError("Sexo inválido.")

        if leitor.tipo_leitor and leitor.tipo_leitor not in TIPOS_LEITOR:
            raise ValueError("Tipo de leitor inválido.")

        # Validar e-mail
        if leitor.email:
            padrao_email = r"^[\w.+-]+@[\w-]+(?:\.[\w-]+)+$"

            if not re.match(padrao_email, leitor.email):
                raise ValueError("E-mail inválido.")

        # Validar telefone
        if leitor.telefone:
            numeros = re.sub(r"\D", "", leitor.telefone)

            if len(numeros) not in (10, 11):
                raise ValueError(
                    "Telefone inválido. Informe DDD e número com 10 ou 11 dígitos."
                )

    # Adicionar
    def adicionar(self, leitor: Leitor):

        leitor.nome = self.normalizar_nome(leitor.nome)
        self.validar_dados(leitor)

        try:
            with self.db.conectar() as conn:

                cursor = conn.execute(
                    """
                    INSERT INTO leitores (
                        nome,
                        matricula,
                        data,
                        sexo,
                        telefone,
                        email,
                        tipo_leitor
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        leitor.nome,
                        leitor.matricula,
                        leitor.data,
                        leitor.sexo,
                        leitor.telefone,
                        leitor.email,
                        leitor.tipo_leitor,
                    ),
                )

                leitor.id = cursor.lastrowid

            return leitor

        except sqlite3.IntegrityError as erro:

            if "leitores.matricula" in str(erro):
                raise ValueError("Já existe um leitor cadastrado com esta matrícula.")

            raise

    # Listar
    def listar(self):

        with self.db.conectar() as conn:

            registros = conn.execute("""
                SELECT
                    id,
                    nome,
                    matricula,
                    data,
                    sexo,
                    telefone,
                    email,
                    tipo_leitor
                FROM leitores
                ORDER BY id
            """).fetchall()

        return [self._converter_registro(registro) for registro in registros]

    # Listar leitores de forma paginada
    def listar_paginado(self, limite, deslocamento):

        with self.db.conectar() as conn:

            registros = conn.execute(
                """
                SELECT
                    id,
                    nome,
                    matricula,
                    data,
                    sexo,
                    telefone,
                    email,
                    tipo_leitor
                FROM leitores
                ORDER BY nome
                LIMIT ? OFFSET ?
                """,
                (limite, deslocamento),
            ).fetchall()

        return [self._converter_registro(registro) for registro in registros]

    # Buscar
    def buscar(self, termo):

        with self.db.conectar() as conn:

            registros = conn.execute(
                """
                SELECT
                    id,
                    nome,
                    matricula,
                    data,
                    sexo,
                    telefone,
                    email,
                    tipo_leitor
                FROM leitores
                WHERE SEM_ACENTO(nome) LIKE SEM_ACENTO(?)
                OR SEM_ACENTO(matricula) LIKE SEM_ACENTO(?)
                ORDER BY nome
                """,
                (f"%{termo}%", f"%{termo}%"),
            ).fetchall()

        return [self._converter_registro(registro) for registro in registros]

    # Pesquisar leitores de forma paginada
    def buscar_paginado(self, termo, limite, deslocamento):

        with self.db.conectar() as conn:

            registros = conn.execute(
                """
                SELECT
                    id,
                    nome,
                    matricula,
                    data,
                    sexo,
                    telefone,
                    email,
                    tipo_leitor
                FROM leitores
                WHERE SEM_ACENTO(nome) LIKE SEM_ACENTO(?)
                OR SEM_ACENTO(matricula) LIKE SEM_ACENTO(?)
                ORDER BY nome
                LIMIT ? OFFSET ?
                """,
                (
                    f"%{termo}%",
                    f"%{termo}%",
                    limite,
                    deslocamento,
                ),
            ).fetchall()

        return [self._converter_registro(registro) for registro in registros]

    # Converter registro em objeto
    def _converter_registro(self, registro):

        return Leitor(
            id=registro[0],
            nome=registro[1],
            matricula=registro[2],
            data=registro[3] or "",
            sexo=registro[4] or "",
            telefone=registro[5] or "",
            email=registro[6] or "",
            tipo_leitor=registro[7] or "",
        )

    # Atualizar
    def atualizar(self, leitor: Leitor):

        leitor.nome = self.normalizar_nome(leitor.nome)
        self.validar_dados(leitor)

        try:
            with self.db.conectar() as conn:

                cursor = conn.execute(
                    """
                    UPDATE leitores
                    SET
                        nome = ?,
                        matricula = ?,
                        data = ?,
                        sexo = ?,
                        telefone = ?,
                        email = ?,
                        tipo_leitor = ?
                    WHERE id = ?
                    """,
                    (
                        leitor.nome,
                        leitor.matricula,
                        leitor.data,
                        leitor.sexo,
                        leitor.telefone,
                        leitor.email,
                        leitor.tipo_leitor,
                        leitor.id,
                    ),
                )

                return cursor.rowcount > 0

        except sqlite3.IntegrityError as erro:

            if "leitores.matricula" in str(erro):
                raise ValueError("Já existe um leitor cadastrado com esta matrícula.")

            raise

    # Excluir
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

    # Contar todos os leitores
    def contar_todos(self):

        with self.db.conectar() as conn:

            cursor = conn.execute("SELECT COUNT(*) FROM leitores")

            return cursor.fetchone()[0]

    # Contar resultados da pesquisa
    def contar_busca(self, termo):

        with self.db.conectar() as conn:

            cursor = conn.execute(
                """
                SELECT COUNT(*)
                FROM leitores
                WHERE SEM_ACENTO(nome) LIKE SEM_ACENTO(?)
                OR SEM_ACENTO(matricula) LIKE SEM_ACENTO(?)
                """,
                (f"%{termo}%", f"%{termo}%"),
            )

            return cursor.fetchone()[0]
