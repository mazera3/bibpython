# database/conexao.py
import sqlite3
from pathlib import Path

from database.migrations import MIGRATIONS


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

        return conn

    def executar_migracoes(self):

        with self.conectar() as conn:

            # Tabela responsável pelo controle das migrações
            conn.execute("""
                CREATE TABLE IF NOT EXISTS migrations (

                    id INTEGER PRIMARY KEY AUTOINCREMENT,

                    migration TEXT NOT NULL UNIQUE,

                    executada_em TEXT NOT NULL

                )
            """)

            # Consulta migrações já executadas
            executadas = {
                linha[0]
                for linha in conn.execute("SELECT migration FROM migrations").fetchall()
            }

            # Executa somente as migrações pendentes
            for nome, migration in MIGRATIONS:

                if nome not in executadas:

                    migration.up(conn)

                    conn.execute(
                        """
                        INSERT INTO migrations (migration, executada_em)
                        VALUES (?, datetime('now', 'localtime'))
                    """,
                        (nome,),
                    )

                    print(f"Migração executada: {nome}")
