from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QFrame,
    QFileDialog,
    QMessageBox,
    QPushButton,
)

from PySide6.QtCore import Qt

from repositories.livro_repository import LivroRepository

from services.relatorio_pdf import RelatorioPDF


class JanelaRelatorios(QDialog):

    def __init__(self):

        super().__init__()

        self.setWindowTitle("Relatórios e Estatísticas")
        self.resize(850, 400)

        self.repository = LivroRepository()

        layout = QVBoxLayout(self)

        titulo = QLabel("Relatórios e Estatísticas")

        titulo.setStyleSheet("""
            font-size: 24px;
            font-weight: bold;
            padding: 10px;
        """)

        layout.addWidget(titulo)

        # Cartões estatísticos
        linha_cartoes = QHBoxLayout()

        estatisticas = self.repository.obter_estatisticas()

        self.criar_cartao(
            linha_cartoes, "Total de livros", estatisticas["total"], "#2563EB"
        )

        self.criar_cartao(
            linha_cartoes, "Disponíveis", estatisticas["disponiveis"], "#16A34A"
        )

        self.criar_cartao(
            linha_cartoes, "Emprestados", estatisticas["emprestados"], "#EA580C"
        )

        self.criar_cartao(
            linha_cartoes,
            "Percentual emprestado",
            f'{estatisticas["percentual_emprestados"]}%',
            "#7C3AED",
        )

        layout.addLayout(linha_cartoes)

        # exportar PDF
        self.btn_exportar = QPushButton("📄 Exportar PDF")
        self.btn_exportar.clicked.connect(self.exportar_pdf)

        linha_botoes = QHBoxLayout()
        linha_botoes.addStretch()
        linha_botoes.addWidget(self.btn_exportar)

        layout.addLayout(linha_botoes)

    def criar_cartao(self, layout, titulo, valor, cor):

        cartao = QFrame()

        cartao.setStyleSheet(f"""
            QFrame {{
                background-color: {cor};
                border-radius: 10px;
            }}
        """)

        conteudo = QVBoxLayout(cartao)

        texto_titulo = QLabel(titulo)

        texto_titulo.setStyleSheet("""
            color: white;
            font-size: 14px;
            font-weight: bold;
        """)

        texto_valor = QLabel(str(valor))

        texto_valor.setStyleSheet("""
            color: white;
            font-size: 30px;
            font-weight: bold;
        """)

        texto_valor.setAlignment(Qt.AlignmentFlag.AlignCenter)

        conteudo.addWidget(texto_titulo)
        conteudo.addWidget(texto_valor)

        conteudo.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(cartao)

    # metodo exportar PDF
    def exportar_pdf(self):

        caminho, _ = QFileDialog.getSaveFileName(
            self, "Salvar relatório", "relatorio_biblioteca.pdf", "Arquivos PDF (*.pdf)"
        )

        if not caminho:
            return

        if not caminho.lower().endswith(".pdf"):
            caminho += ".pdf"

        try:
            estatisticas = self.repository.obter_estatisticas()
            livros = self.repository.listar()

            RelatorioPDF.gerar(caminho, estatisticas, livros)

            QMessageBox.information(
                self, "Exportação concluída", "Relatório PDF gerado com sucesso!"
            )

        except Exception as erro:
            QMessageBox.warning(
                self, "Erro na exportação", f"Não foi possível gerar o PDF:\n{erro}"
            )
