from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QFileDialog,
    QMessageBox,
    QPushButton,
)
from PySide6.QtCore import Qt
from repositories.livro_repository import LivroRepository
from services.relatorio_pdf import RelatorioPDF


class JanelaRelatorios(QWidget):

    def __init__(self):
        super().__init__()

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        titulo = QLabel("Relatórios")
        titulo.setStyleSheet("""
            font-size: 24px;
            font-weight: bold;
            padding: 10px;
        """)

        layout.addWidget(titulo)

        descricao = QLabel("Gere relatórios da biblioteca em formato PDF.")
        descricao.setStyleSheet("""
            font-size: 14px;
            padding: 5px 10px;
        """)

        layout.addWidget(descricao)

        linha_botoes = QHBoxLayout()
        linha_botoes.addStretch()

        self.btn_exportar = QPushButton("📄 Exportar PDF")
        self.btn_exportar.clicked.connect(self.exportar_pdf)

        linha_botoes.addWidget(self.btn_exportar)
        layout.addLayout(linha_botoes)

        layout.addStretch()

    def exportar_pdf(self):

        caminho, _ = QFileDialog.getSaveFileName(
            self, "Salvar relatório", "relatorio_biblioteca.pdf", "Arquivos PDF (*.pdf)"
        )

        if not caminho:
            return

        if not caminho.lower().endswith(".pdf"):
            caminho += ".pdf"

        try:
            repository = LivroRepository()

            estatisticas = repository.obter_estatisticas()
            livros = repository.listar()

            RelatorioPDF.gerar(caminho, estatisticas, livros)

            QMessageBox.information(
                self, "Exportação concluída", "Relatório PDF gerado com sucesso!"
            )

        except Exception as erro:
            QMessageBox.warning(
                self, "Erro na exportação", f"Não foi possível gerar o PDF:\n{erro}"
            )
