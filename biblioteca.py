import sys
import sqlite3
from pathlib import Path
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLineEdit, QPushButton, QTableWidget, QTableWidgetItem,
    QHeaderView, QMessageBox, QLabel
)


class BancoBiblioteca:
    def __init__(self):
        # Salva na pasta do usuário para funcionar igual no Linux e no Windows
        pasta_dados = Path.home() / "BibliotecaApp"
        pasta_dados.mkdir(parents=True, exist_ok=True)
        self.caminho_db = pasta_dados / "biblioteca.db"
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

    def adicionar_livro(self, titulo, autor, isbn, ano):
        with self.conectar() as conn:
            conn.execute(
                "INSERT INTO livros (titulo, autor, isbn, ano) VALUES (?, ?, ?, ?)",
                (titulo, autor, isbn, ano)
            )

    def listar_livros(self, filtro=""):
        with self.conectar() as conn:
            cursor = conn.cursor()
            if filtro:
                termo = f"%{filtro}%"
                cursor.execute(
                    "SELECT id, titulo, autor, isbn, ano, status FROM livros "
                    "WHERE titulo LIKE ? OR autor LIKE ? OR isbn LIKE ? ORDER BY id DESC",
                    (termo, termo, termo)
                )
            else:
                cursor.execute(
                    "SELECT id, titulo, autor, isbn, ano, status FROM livros ORDER BY id DESC"
                )
            return cursor.fetchall()

    def alternar_status(self, livro_id, status_atual):
        novo_status = "Emprestado" if status_atual == "Disponível" else "Disponível"
        with self.conectar() as conn:
            conn.execute("UPDATE livros SET status = ? WHERE id = ?", (novo_status, livro_id))

    def excluir_livro(self, livro_id):
        with self.conectar() as conn:
            conn.execute("DELETE FROM livros WHERE id = ?", (livro_id,))


class JanelaPrincipal(QMainWindow):
    def __init__(self):
        super().__init__()
        self.db = BancoBiblioteca()
        self.setWindowTitle("Gerenciador de Biblioteca")
        self.resize(850, 520)

        widget_central = QWidget()
        self.setCentralWidget(widget_central)
        layout_principal = QVBoxLayout(widget_central)

        # --- Formulário de Cadastro ---
        layout_cadastro = QHBoxLayout()
        self.input_titulo = QLineEdit()
        self.input_titulo.setPlaceholderText("Título do livro *")
        self.input_autor = QLineEdit()
        self.input_autor.setPlaceholderText("Autor *")
        self.input_isbn = QLineEdit()
        self.input_isbn.setPlaceholderText("ISBN")
        self.input_ano = QLineEdit()
        self.input_ano.setPlaceholderText("Ano")
        self.input_ano.setMaximumWidth(80)

        btn_adicionar = QPushButton("Adicionar Livro")
        btn_adicionar.clicked.connect(self.salvar_livro)

        layout_cadastro.addWidget(self.input_titulo)
        layout_cadastro.addWidget(self.input_autor)
        layout_cadastro.addWidget(self.input_isbn)
        layout_cadastro.addWidget(self.input_ano)
        layout_cadastro.addWidget(btn_adicionar)
        layout_principal.addLayout(layout_cadastro)

        # --- Barra de Busca ---
        layout_busca = QHBoxLayout()
        layout_busca.addWidget(QLabel("Buscar:"))
        self.input_busca = QLineEdit()
        self.input_busca.setPlaceholderText("Digite título, autor ou ISBN...")
        self.input_busca.textChanged.connect(self.carregar_tabela)
        layout_busca.addWidget(self.input_busca)
        layout_principal.addLayout(layout_busca)

        # --- Tabela de Livros ---
        self.tabela = QTableWidget(0, 6)
        self.tabela.setHorizontalHeaderLabels(["ID", "Título", "Autor", "ISBN", "Ano", "Status"])
        self.tabela.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.tabela.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        self.tabela.setSelectionBehavior(QTableWidget.SelectRows)
        self.tabela.setEditTriggers(QTableWidget.NoEditTriggers)
        layout_principal.addWidget(self.tabela)

        # --- Botões de Ação ---
        layout_acoes = QHBoxLayout()
        btn_status = QPushButton("Emprestar / Devolver")
        btn_status.clicked.connect(self.mudar_status_selecionado)

        btn_excluir = QPushButton("Excluir Selecionado")
        btn_excluir.clicked.connect(self.excluir_selecionado)

        layout_acoes.addStretch()
        layout_acoes.addWidget(btn_status)
        layout_acoes.addWidget(btn_excluir)
        layout_principal.addLayout(layout_acoes)

        self.carregar_tabela()

    def salvar_livro(self):
        titulo = self.input_titulo.text().strip()
        autor = self.input_autor.text().strip()
        isbn = self.input_isbn.text().strip()
        ano = self.input_ano.text().strip()

        if not titulo or not autor:
            QMessageBox.warning(self, "Campos obrigatórios", "Preencha pelo menos Título e Autor.")
            return

        self.db.adicionar_livro(titulo, autor, isbn, ano)
        self.input_titulo.clear()
        self.input_autor.clear()
        self.input_isbn.clear()
        self.input_ano.clear()
        self.carregar_tabela()

    def carregar_tabela(self):
        filtro = self.input_busca.text().strip()
        livros = self.db.listar_livros(filtro)
        self.tabela.setRowCount(0)

        for linha_idx, dados in enumerate(livros):
            self.tabela.insertRow(linha_idx)
            for col_idx, valor in enumerate(dados):
                item = QTableWidgetItem(str(valor))
                if col_idx in (0, 4, 5):
                    item.setTextAlignment(Qt.AlignCenter)
                self.tabela.setItem(linha_idx, col_idx, item)

    def mudar_status_selecionado(self):
        linha = self.tabela.currentRow()
        if linha < 0:
            QMessageBox.information(self, "Aviso", "Selecione um livro na tabela.")
            return
        livro_id = int(self.tabela.item(linha, 0).text())
        status_atual = self.tabela.item(linha, 5).text()
        self.db.alternar_status(livro_id, status_atual)
        self.carregar_tabela()

    def excluir_selecionado(self):
        linha = self.tabela.currentRow()
        if linha < 0:
            QMessageBox.information(self, "Aviso", "Selecione um livro na tabela.")
            return
        livro_id = int(self.tabela.item(linha, 0).text())
        titulo = self.tabela.item(linha, 1).text()

        resposta = QMessageBox.question(
            self, "Confirmar exclusão", f"Deseja realmente excluir '{titulo}'?"
        )
        if resposta == QMessageBox.Yes:
            self.db.excluir_livro(livro_id)
            self.carregar_tabela()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    janela = JanelaPrincipal()
    janela.show()
    sys.exit(app.exec())
