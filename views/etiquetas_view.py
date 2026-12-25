import re

from PySide6.QtWidgets import (
    QFormLayout,
    QLineEdit,
    QDialogButtonBox,
    QLabel,
    QPushButton,
    QFileDialog,
)

from PySide6.QtCore import Qt
from utils.dialogo_overlay import DialogoOverlay
from repositories.exemplar_repository import ExemplarRepository
from services.relatorio_pdf import RelatorioPDF


class EtiquetasView(DialogoOverlay):

    def __init__(self, parent=None):

        super().__init__(parent)

        self.repo = ExemplarRepository()

        self.setWindowTitle("Gerar Etiquetas de Tombos")
        self.setDialogWidth(520)

        layout = self.conteudo_layout

        formulario = QFormLayout()
        formulario.setSpacing(10)

        # ==========================================
        # OPÇÃO 1 - INTERVALO
        # ==========================================

        self.campo_inicial = QLineEdit()
        self.campo_inicial.setPlaceholderText("Ex.: 1A001")

        self.campo_final = QLineEdit()
        self.campo_final.setPlaceholderText("Ex.: 1A050")

        formulario.addRow("Tombo inicial:", self.campo_inicial)
        formulario.addRow("Tombo final:", self.campo_final)

        layout.addLayout(formulario)

        self.btn_intervalo = QPushButton("Gerar por intervalo")
        self.btn_intervalo.clicked.connect(self.gerar_por_intervalo)

        layout.addWidget(self.btn_intervalo)

        # ==========================================
        # OPÇÃO 2 - LISTA
        # ==========================================

        separador = QLabel("OU")
        separador.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(separador)

        formulario_lista = QFormLayout()
        formulario_lista.setSpacing(10)

        self.campo_lista = QLineEdit()
        self.campo_lista.setPlaceholderText("Ex.: 1A001, 1A002; 1A005")

        formulario_lista.addRow("Lista de tombos:", self.campo_lista)

        layout.addLayout(formulario_lista)

        self.btn_lista = QPushButton("Gerar por lista")
        self.btn_lista.clicked.connect(self.gerar_por_lista)

        layout.addWidget(self.btn_lista)

        # ==========================================
        # BOTÕES
        # ==========================================

        botoes = QDialogButtonBox(QDialogButtonBox.StandardButton.Cancel)

        botoes.rejected.connect(self.reject)

        layout.addWidget(botoes)

    # ==========================================
    # MENSAGENS
    # ==========================================

    def mostrar_aviso(self, texto):

        dialogo = DialogoOverlay(self)

        dialogo.setWindowTitle("Atenção")
        dialogo.setDialogWidth(380)

        mensagem = QLabel(texto)
        mensagem.setWordWrap(True)

        dialogo.conteudo_layout.addWidget(mensagem)

        botoes = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok)

        botoes.accepted.connect(dialogo.accept)

        dialogo.conteudo_layout.addWidget(botoes)

        dialogo.exec()

    def mostrar_sucesso(self, texto):

        dialogo = DialogoOverlay(self)

        dialogo.setWindowTitle("Operação concluída")
        dialogo.setDialogWidth(380)

        mensagem = QLabel(texto)
        mensagem.setWordWrap(True)

        dialogo.conteudo_layout.addWidget(mensagem)

        botoes = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok)

        botoes.accepted.connect(dialogo.accept)

        dialogo.conteudo_layout.addWidget(botoes)

        dialogo.exec()

    # ==========================================
    # GERAR POR INTERVALO
    # ==========================================

    def gerar_por_intervalo(self):

        inicial = self.campo_inicial.text().strip().upper()
        final = self.campo_final.text().strip().upper()

        if not inicial or not final:
            self.mostrar_aviso("Informe o tombo inicial e o tombo final.")
            return

        try:

            exemplares = self.repo.buscar_por_intervalo(
                inicial,
                final,
            )

            self.processar_geracao(exemplares)

        except ValueError as erro:

            self.mostrar_aviso(str(erro))

        except Exception as erro:

            self.mostrar_aviso(f"Não foi possível buscar os exemplares:\n{erro}")

    # ==========================================
    # GERAR POR LISTA
    # ==========================================

    def gerar_por_lista(self):

        texto = self.campo_lista.text().strip()

        if not texto:
            self.mostrar_aviso("Informe pelo menos um tombo.")
            return

        tombos = [
            tombo.strip().upper() for tombo in re.split(r"[;,]", texto) if tombo.strip()
        ]

        # Verificar duplicidades
        if len(tombos) != len(set(tombos)):

            self.mostrar_aviso("A lista contém tombos duplicados.")
            return

        try:

            exemplares = self.repo.buscar_varios_por_tombo(tombos)

            encontrados = {str(exemplar["tombo"]).upper() for exemplar in exemplares}

            nao_encontrados = [tombo for tombo in tombos if tombo not in encontrados]

            if nao_encontrados:

                self.mostrar_aviso(
                    "Os seguintes tombos não existem:\n\n" + ", ".join(nao_encontrados)
                )
                return

            self.processar_geracao(exemplares)

        except Exception as erro:

            self.mostrar_aviso(f"Não foi possível buscar os exemplares:\n{erro}")

    # ==========================================
    # PROCESSAR GERAÇÃO DO PDF
    # ==========================================

    def processar_geracao(self, exemplares):

        if not exemplares:

            self.mostrar_aviso("Não foram encontrados exemplares para gerar etiquetas.")
            return

        caminho, _ = QFileDialog.getSaveFileName(
            self,
            "Salvar etiquetas",
            "etiquetas_tombos.pdf",
            "Arquivos PDF (*.pdf)",
        )

        if not caminho:
            return

        if not caminho.lower().endswith(".pdf"):
            caminho += ".pdf"

        try:

            RelatorioPDF.gerar_etiquetas(
                caminho,
                exemplares,
            )

            self.mostrar_sucesso(
                f"PDF gerado com sucesso!\n\n" f"Total de etiquetas: {len(exemplares)}"
            )

            self.accept()

        except Exception as erro:

            self.mostrar_aviso(f"Não foi possível gerar as etiquetas:\n{erro}")
