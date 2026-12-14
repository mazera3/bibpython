import sqlite3
from datetime import datetime
from pathlib import Path

from database.conexao import BancoDados


class BackupService:

    def __init__(self, banco_dados=None):
        self.db = banco_dados or BancoDados(inicializar=False)

    # Cria o backup
    def criar_backup(self, caminho):

        destino = Path(caminho)

        if not self.db.caminho_db.exists():
            raise FileNotFoundError("Banco de dados não encontrado.")

        if destino.resolve() == self.db.caminho_db.resolve():
            raise ValueError("O destino não pode ser o próprio banco de dados.")

        origem = self.db.conectar()
        copia = sqlite3.connect(str(destino))

        try:
            origem.backup(copia)

        finally:
            origem.close()
            copia.close()

        return destino

    # restaura o backup
    def restaurar_backup(self, caminho):

        origem_backup = Path(caminho)

        if not origem_backup.exists():
            raise FileNotFoundError("Arquivo de backup não encontrado.")

        if origem_backup.resolve() == self.db.caminho_db.resolve():
            raise ValueError("O arquivo selecionado é o próprio banco de dados atual.")

        # 1. Validar o arquivo de backup
        origem = sqlite3.connect(str(origem_backup))

        try:
            cursor = origem.cursor()

            cursor.execute("PRAGMA integrity_check")
            resultado = cursor.fetchone()

            if resultado[0] != "ok":
                raise ValueError("O arquivo de backup está corrompido.")

            cursor.execute("""
                SELECT name
                FROM sqlite_master
                WHERE type = 'table' AND name = 'livros'
            """)

            if cursor.fetchone() is None:
                raise ValueError("O arquivo não contém a tabela de livros.")

        finally:
            origem.close()

        # 2. Criar backup de segurança, se o banco existir
        caminho_seguranca = None

        if self.db.banco_existia_antes and self.db.caminho_db.exists():

            data_hora = datetime.now().strftime("%Y%m%d_%H%M%S")

            caminho_seguranca = (
                self.db.caminho_db.parent / f"backup_seguranca_{data_hora}.db"
            )

            self.criar_backup(caminho_seguranca)

        # 3. Restaurar o banco de dados
        origem = sqlite3.connect(str(origem_backup))
        destino = self.db.conectar()

        try:
            origem.backup(destino)

        finally:
            origem.close()
            destino.close()

        return caminho_seguranca
