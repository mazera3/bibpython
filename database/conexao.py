import sqlite3
from pathlib import Path


class BancoDados:

    def __init__(self):

        # Diretório onde os dados serão armazenados
        pasta_dados = Path.home() / "BibliotecaApp"

        pasta_dados.mkdir(parents=True, exist_ok=True)

        # Caminho do banco de dados
        self.caminho_db = pasta_dados / "biblioteca.db"
        
        # Cria as tabelas se ainda não existirem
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