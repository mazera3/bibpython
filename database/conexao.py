import sqlite3
from pathlib import Path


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
            self.criar_tabelas()

    def conectar(self):

        return sqlite3.connect(self.caminho_db)

    def criar_tabelas(self):

        with self.conectar() as conn:

            conn.execute("""
                CREATE TABLE IF NOT EXISTS livros (

                    id INTEGER PRIMARY KEY AUTOINCREMENT,

                    titulo TEXT NOT NULL,

                    autor TEXT NOT NULL,

                    isbn TEXT,

                    ano TEXT,

                    status TEXT DEFAULT 'Disponível'

                )
            """)
