# database/conexao.py
import sqlite3
from pathlib import Path
import unicodedata
from database.migrations import MIGRATIONS


def sem_acento(texto):

    if texto is None:
        return ""

    texto = unicodedata.normalize("NFD", str(texto))

    texto = "".join(
        caractere for caractere in texto if unicodedata.category(caractere) != "Mn"
    )

    return texto.casefold()


class BancoDados:

    def __init__(self, inicializar=True):

        # Diretório onde os dados serão armazenados
        pasta_dados = Path.home() / "BibliotecaApp"

        pasta_dados.mkdir(parents=True, exist_ok=True)

        # Caminho do banco de dados
        self.caminho_db = pasta_dados / "biblioteca.db"

        # Verifica se o banco já existia antes da inicialização
        self.banco_existia_antes = self.caminho_db.exists()

        if inicializar:
            self.executar_migracoes()

    def conectar(self):

        conn = sqlite3.connect(self.caminho_db)

        # Habilita chaves estrangeiras
        conn.execute("PRAGMA foreign_keys = ON")

        # Pesquisa ignorando acentos
        conn.create_function("SEM_ACENTO", 1, sem_acento)

        return conn

    def executar_migracoes(self):

        conn = self.conectar()

        try:

            # Cria a tabela de controle
            conn.execute("""
                CREATE TABLE IF NOT EXISTS migrations (

                    id INTEGER PRIMARY KEY AUTOINCREMENT,

                    migration TEXT NOT NULL UNIQUE,

                    executada_em TEXT NOT NULL

                )
            """)

            executadas = {
                linha[0]
                for linha in conn.execute("SELECT migration FROM migrations").fetchall()
            }

            for nome, migration in MIGRATIONS:

                if nome in executadas:
                    continue

                if nome == "m008_tornar_data_leitor_opcional":

                    # Desativa antes de iniciar a transação
                    conn.commit()
                    conn.execute("PRAGMA foreign_keys = OFF")

                migration.up(conn)

                conn.execute(
                    """
                    INSERT INTO migrations (migration, executada_em)
                    VALUES (?, datetime('now', 'localtime'))
                    """,
                    (nome,),
                )

                conn.commit()

                if nome == "m008_tornar_data_leitor_opcional":

                    # Reativa depois do commit
                    conn.execute("PRAGMA foreign_keys = ON")

                    # Verifica integridade dos relacionamentos
                    problemas = conn.execute("PRAGMA foreign_key_check").fetchall()

                    if problemas:
                        raise sqlite3.IntegrityError(
                            f"Problemas nas chaves estrangeiras: {problemas}"
                        )

                print(f"Migração executada: {nome}")

        except Exception:

            conn.rollback()
            raise

        finally:

            conn.close()
