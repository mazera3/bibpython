from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QFileDialog,
    QMessageBox,
    QPushButton,
    QDialog,
    QFrame,
)
from PySide6.QtCore import Qt
from repositories.livro_repository import LivroRepository
from services.relatorio_pdf import RelatorioPDF
from repositories.exemplar_repository import ExemplarRepository
from repositories.autor_repository import AutorRepository
from repositories.editora_repository import EditoraRepository
from repositories.leitor_repository import LeitorRepository
from repositories.emprestimo_repository import EmprestimoRepository
from views.etiquetas_view import EtiquetasView


class JanelaRelatorios(QWidget):

    def __init__(self):
        super().__init__()

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        titulo = QLabel("Relatórios")
        titulo.setObjectName("tituloRelatorios")
        layout.addWidget(titulo)

        descricao = QLabel("Gere relatórios da biblioteca em formato PDF.")
        descricao.setObjectName("descricaoRelatorios")
        layout.addWidget(descricao)

        # **** Botões ****
        linha_botoes = QVBoxLayout()
        linha_botoes.setSpacing(10)
        linha_botoes.setAlignment(Qt.AlignmentFlag.AlignLeft)

        # Relatório de livros
        self.btn_exportar = QPushButton("📚 Relatório de Livros")
        self.btn_exportar.setObjectName("btnRelatorioLivros")
        self.btn_exportar.setFixedSize(230, 38)
        self.btn_exportar.clicked.connect(self.exportar_pdf)
        linha_botoes.addWidget(self.btn_exportar)

        # Relatório de exemplares
        self.btn_exemplares = QPushButton("📋 Relatório de Exemplares")
        self.btn_exemplares.setObjectName("btnRelatorioExemplares")
        self.btn_exemplares.setFixedSize(230, 38)
        self.btn_exemplares.clicked.connect(self.exportar_exemplares_pdf)
        linha_botoes.addWidget(self.btn_exemplares)

        # Relatório de leitores
        self.btn_leitores = QPushButton("👥 Relatório de Leitores")
        self.btn_leitores.setObjectName("btnRelatorioLeitores")
        self.btn_leitores.setFixedSize(230, 38)
        self.btn_leitores.clicked.connect(self.exportar_leitores_pdf)
        linha_botoes.addWidget(self.btn_leitores)

        # Histórico de empréstimos
        self.btn_historico = QPushButton("📜 Histórico de Empréstimos")
        self.btn_historico.setObjectName("btnRelatorioHistorico")
        self.btn_historico.setFixedSize(230, 38)
        self.btn_historico.clicked.connect(self.exportar_historico_pdf)
        linha_botoes.addWidget(self.btn_historico)

        # Leitores em atraso
        self.btn_leitores_atraso = QPushButton("⌛ Leitores em Atraso")
        self.btn_leitores_atraso.setObjectName("btnRelatorioAtrasos")
        self.btn_leitores_atraso.setFixedSize(230, 38)
        self.btn_leitores_atraso.clicked.connect(self.exportar_leitores_atraso_pdf)
        linha_botoes.addWidget(self.btn_leitores_atraso)

        # Etiquetas de tombos
        self.btn_etiquetas = QPushButton("🖨️ Etiquetas de Tombos")
        self.btn_etiquetas.setObjectName("btnRelatorioEtiquetas")
        self.btn_etiquetas.setFixedSize(230, 38)
        self.btn_etiquetas.clicked.connect(self.abrir_etiquetas)
        linha_botoes.addWidget(self.btn_etiquetas)

        # **********

        linha_botoes.addStretch()

        layout.addLayout(linha_botoes)

        layout.addStretch()

    # Exportar relatorio de livros
    def exportar_pdf(self):

        caminho, _ = QFileDialog.getSaveFileName(
            self,
            "Salvar relatório de livros",
            "relatorio_livros.pdf",
            "Arquivos PDF (*.pdf)",
        )

        if not caminho:
            return

        if not caminho.lower().endswith(".pdf"):
            caminho += ".pdf"

        try:
            # Repositórios
            livros_repo = LivroRepository()
            exemplares_repo = ExemplarRepository()
            autores_repo = AutorRepository()
            editoras_repo = EditoraRepository()
            leitores_repo = LeitorRepository()
            emprestimos_repo = EmprestimoRepository()

            estatisticas = {
                "total_livros": livros_repo.contar_todos(),
                "total_exemplares": exemplares_repo.contar_todos(),
                "total_autores": autores_repo.contar_todos(),
                "total_editoras": editoras_repo.contar_todas(),
                "total_leitores": len(leitores_repo.listar()),
                "emprestimos_ativos": emprestimos_repo.contar_ativos(),
            }

            livros = livros_repo.listar()

            RelatorioPDF.gerar(caminho, estatisticas, livros)

            self.mostrar_sucesso("Relatório de livros gerado com sucesso!")

        except Exception as erro:
            QMessageBox.warning(
                self, "Erro na exportação", f"Não foi possível gerar o PDF:\n{erro}"
            )

    # Exportar relatorio de Exemplares
    def exportar_exemplares_pdf(self):

        caminho, _ = QFileDialog.getSaveFileName(
            self,
            "Salvar relatório de exemplares",
            "relatorio_exemplares.pdf",
            "Arquivos PDF (*.pdf)",
        )

        if not caminho:
            return

        if not caminho.lower().endswith(".pdf"):
            caminho += ".pdf"

        try:

            exemplares_repo = ExemplarRepository()

            exemplares = exemplares_repo.listar()

            RelatorioPDF.gerar_exemplares(caminho, exemplares)

            self.mostrar_sucesso("Relatório de exemplares gerado com sucesso!")

        except Exception as erro:

            QMessageBox.warning(
                self,
                "Erro na exportação",
                f"Não foi possível gerar o relatório:\n{erro}",
            )

    # Exportar relatório de leitores em atraso
    def exportar_leitores_atraso_pdf(self):

        caminho, _ = QFileDialog.getSaveFileName(
            self,
            "Salvar relatório de leitores em atraso",
            "relatorio_leitores_em_atraso.pdf",
            "Arquivos PDF (*.pdf)",
        )

        if not caminho:
            return

        if not caminho.lower().endswith(".pdf"):
            caminho += ".pdf"

        try:

            emprestimos_repo = EmprestimoRepository()

            emprestimos = emprestimos_repo.listar_atrasados()

            RelatorioPDF.gerar_leitores_em_atraso(caminho, emprestimos)

            self.mostrar_sucesso("Relatório de leitores em atraso gerado com sucesso!")

        except Exception as erro:

            QMessageBox.warning(
                self,
                "Erro na exportação",
                f"Não foi possível gerar o relatório:\n{erro}",
            )

    # Exportar relatório de leitores
    def exportar_leitores_pdf(self):

        caminho, _ = QFileDialog.getSaveFileName(
            self,
            "Salvar relatório de leitores",
            "relatorio_leitores.pdf",
            "Arquivos PDF (*.pdf)",
        )

        if not caminho:
            return

        if not caminho.lower().endswith(".pdf"):
            caminho += ".pdf"

        try:
            leitores_repo = LeitorRepository()
            leitores = leitores_repo.listar()

            RelatorioPDF.gerar_leitores(caminho, leitores)

            self.mostrar_sucesso("Relatório de leitores gerado com sucesso!")

        except Exception as erro:
            QMessageBox.warning(
                self,
                "Erro na exportação",
                f"Não foi possível gerar o PDF:\n{erro}",
            )

    def resizeEvent(self, event):

        if hasattr(self, "overlay") and self.overlay:
            self.overlay.setGeometry(self.rect())

        super().resizeEvent(event)

    # Mensagem de Sucesso
    def mostrar_sucesso(self, texto):

        # Camada sobreposta à janela de relatórios
        self.overlay = QWidget(self)
        overlay = self.overlay
        overlay.setGeometry(self.rect())
        overlay.setStyleSheet("""
            background-color: rgba(0, 0, 0, 70);
        """)

        layout_overlay = QVBoxLayout(overlay)
        layout_overlay.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout_overlay.setContentsMargins(0, 0, 0, 0)

        # Cartão da mensagem
        cartao = QFrame()
        cartao.setFixedSize(420, 180)

        cartao.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #d1d5db;
                border-radius: 10px;
            }
        """)

        layout = QVBoxLayout(cartao)
        layout.setContentsMargins(25, 20, 25, 20)
        layout.setSpacing(20)

        mensagem = QLabel("✓  " + texto)
        mensagem.setAlignment(Qt.AlignmentFlag.AlignCenter)
        mensagem.setWordWrap(True)

        mensagem.setStyleSheet("""
            QLabel {
                font-size: 14px;
                color: #166534;
                border: none;
            }
        """)

        layout.addWidget(mensagem)

        linha_botao = QHBoxLayout()
        linha_botao.addStretch()

        btn_ok = QPushButton("OK")
        btn_ok.setFixedSize(90, 32)
        btn_ok.clicked.connect(overlay.deleteLater)

        linha_botao.addWidget(btn_ok)
        linha_botao.addStretch()

        layout.addLayout(linha_botao)

        layout_overlay.addWidget(cartao)

        overlay.show()
        overlay.raise_()

    # Exportar histórico de empréstimos
    def exportar_historico_pdf(self):

        caminho, _ = QFileDialog.getSaveFileName(
            self,
            "Salvar histórico de empréstimos",
            "historico_emprestimos.pdf",
            "Arquivos PDF (*.pdf)",
        )

        if not caminho:
            return

        if not caminho.lower().endswith(".pdf"):
            caminho += ".pdf"

        try:
            emprestimos_repo = EmprestimoRepository()

            historico = emprestimos_repo.listar_historico()

            RelatorioPDF.gerar_historico_emprestimos(
                caminho,
                historico,
            )

            self.mostrar_sucesso("Histórico de empréstimos gerado com sucesso!")

        except Exception as erro:
            QMessageBox.warning(
                self,
                "Erro na exportação",
                f"Não foi possível gerar o histórico:\n{erro}",
            )

    # Abrir geração de etiquetas
    def abrir_etiquetas(self):

        dialogo = EtiquetasView(self)
        dialogo.exec()
