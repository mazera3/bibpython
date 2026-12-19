# views/exemplares_view.py
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QSpinBox,
    QDialogButtonBox,
)

from repositories.exemplar_repository import ExemplarRepository
from services.exemplar_service import ExemplarService
from utils.dialogo_overlay import DialogoOverlay


class ExemplaresView(QWidget):

    voltar_solicitado = Signal()

    def __init__(self, parent=None):

        super().__init__(parent)

        self.repository = ExemplarRepository()
        self.service = ExemplarService()

        self.livro = None

        # Layout principal
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        # --------------------------------------------------
        # CABEÇALHO
        # --------------------------------------------------

        titulo = QLabel("Gerenciamento de Exemplares")

        titulo.setStyleSheet("""
            font-size: 24px;
            font-weight: bold;
            padding: 15px;
        """)

        layout.addWidget(titulo)

        self.label_livro = QLabel("Nenhum livro selecionado")
        self.label_livro.setStyleSheet("""
            font-size: 16px;
            font-weight: bold;
            padding: 8px;
        """)

        layout.addWidget(self.label_livro)

        # --------------------------------------------------
        # ESTATÍSTICAS
        # --------------------------------------------------

        layout_estatisticas = QHBoxLayout()

        self.label_total = QLabel("Total: 0")
        self.label_disponiveis = QLabel("Disponíveis: 0")
        self.label_emprestados = QLabel("Emprestados: 0")
        self.label_danificados = QLabel("Danificados: 0")

        for label in (
            self.label_total,
            self.label_disponiveis,
            self.label_emprestados,
            self.label_danificados,
        ):

            label.setAlignment(Qt.AlignmentFlag.AlignCenter)

            label.setStyleSheet("""
                QLabel {
                    font-size: 14px;
                    font-weight: bold;
                    padding: 15px;
                    border: 1px solid #d1d5db;
                    border-radius: 6px;
                }
            """)

            layout_estatisticas.addWidget(label)

        layout.addLayout(layout_estatisticas)

        # --------------------------------------------------
        # BARRA DE FERRAMENTAS
        # --------------------------------------------------

        barra = QHBoxLayout()

        self.btn_adicionar = QPushButton("Adicionar exemplares")
        self.btn_adicionar.clicked.connect(self.adicionar_exemplares)

        self.btn_atualizar = QPushButton("Atualizar")
        self.btn_atualizar.clicked.connect(self.carregar_exemplares)

        self.btn_excluir = QPushButton("Excluir exemplar")
        self.btn_excluir.setObjectName("btnExcluir")
        self.btn_excluir.clicked.connect(self.excluir_exemplar)

        barra.addWidget(self.btn_adicionar)
        barra.addWidget(self.btn_atualizar)
        barra.addWidget(self.btn_excluir)
        barra.addStretch()

        layout.addLayout(barra)

        # --------------------------------------------------
        # TABELA DE EXEMPLARES
        # --------------------------------------------------

        self.tabela = QTableWidget()

        self.tabela.setColumnCount(4)

        self.tabela.setHorizontalHeaderLabels(
            [
                "ID",
                "Tombo",
                "Livro",
                "Status",
            ]
        )

        self.tabela.setAlternatingRowColors(True)

        self.tabela.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)

        self.tabela.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)

        self.tabela.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)

        self.tabela.verticalHeader().setVisible(False)

        cabecalho = self.tabela.horizontalHeader()

        cabecalho.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        cabecalho.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)

        layout.addWidget(self.tabela, stretch=1)

        # --------------------------------------------------
        # RODAPÉ
        # --------------------------------------------------

        rodape = QHBoxLayout()

        rodape.addStretch()

        self.btn_voltar = QPushButton("Voltar para Livros")
        self.btn_voltar.clicked.connect(self.voltar_solicitado.emit)

        rodape.addWidget(self.btn_voltar)

        layout.addLayout(rodape)

    # --------------------------------------------------
    # RECEBER LIVRO SELECIONADO
    # --------------------------------------------------

    def carregar_livro(self, livro):

        self.livro = livro

        self.label_livro.setText(
            f"Livro: {livro.titulo} | " f"Código de localização: {livro.codigo}"
        )

        self.carregar_exemplares()

    # --------------------------------------------------
    # CARREGAR EXEMPLARES
    # --------------------------------------------------

    def carregar_exemplares(self):

        if self.livro is None:
            return

        exemplares = self.repository.listar_por_livro(self.livro.id)

        self.tabela.setRowCount(len(exemplares))

        for linha, exemplar in enumerate(exemplares):

            self.tabela.setItem(linha, 0, QTableWidgetItem(str(exemplar.id)))

            self.tabela.setItem(linha, 1, QTableWidgetItem(exemplar.tombo))

            self.tabela.setItem(linha, 2, QTableWidgetItem(exemplar.livro_titulo))

            item_status = QTableWidgetItem(exemplar.status)

            item_status.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

            self.tabela.setItem(linha, 3, item_status)

        self.atualizar_estatisticas()

    # --------------------------------------------------
    # ATUALIZAR ESTATÍSTICAS
    # --------------------------------------------------

    def atualizar_estatisticas(self):

        if self.livro is None:
            return

        dados = self.repository.contar_por_livro(self.livro.id)

        self.label_total.setText(f"Total: {dados['total']}")

        self.label_disponiveis.setText(f"Disponíveis: {dados['disponiveis']}")

        self.label_emprestados.setText(f"Emprestados: {dados['emprestados']}")

        self.label_danificados.setText(f"Danificados: {dados['danificados']}")

    # --------------------------------------------------
    # ADICIONAR EXEMPLARES
    # --------------------------------------------------

    def adicionar_exemplares(self):

        if self.livro is None:
            return

        dialogo = DialogoOverlay(self)

        dialogo.setWindowTitle("Adicionar exemplares")
        dialogo.setDialogWidth(400)

        mensagem = QLabel(
            f"Livro: {self.livro.titulo}\n\n" "Informe a quantidade de exemplares:"
        )

        mensagem.setWordWrap(True)

        dialogo.conteudo_layout.addWidget(mensagem)

        quantidade = QSpinBox()
        quantidade.setMinimum(1)
        quantidade.setMaximum(9999)
        quantidade.setValue(1)

        dialogo.conteudo_layout.addWidget(quantidade)

        botoes = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )

        botoes.accepted.connect(dialogo.accept)
        botoes.rejected.connect(dialogo.reject)

        dialogo.conteudo_layout.addWidget(botoes)

        if dialogo.exec() != DialogoOverlay.Accepted:
            return

        try:

            exemplares = self.service.adicionar_exemplares(
                self.livro.id, quantidade.value()
            )

            self.carregar_exemplares()

            tombos = ", ".join(exemplar.tombo for exemplar in exemplares)

            self.mostrar_sucesso(
                f"{len(exemplares)} exemplar(es) cadastrado(s).\n\n" f"Tombos: {tombos}"
            )

        except ValueError as erro:

            self.mostrar_aviso(str(erro))

        except Exception as erro:

            self.mostrar_aviso(f"Não foi possível cadastrar os exemplares.\n\n{erro}")

    # --------------------------------------------------
    # MENSAGENS
    # --------------------------------------------------

    def mostrar_sucesso(self, texto):

        dialogo = DialogoOverlay(self)

        dialogo.setWindowTitle("Operação concluída")
        dialogo.setDialogWidth(430)

        mensagem = QLabel("✔  " + texto)
        mensagem.setWordWrap(True)

        mensagem.setStyleSheet("""
            font-size: 14px;
            padding: 10px;
        """)

        dialogo.conteudo_layout.addWidget(mensagem)

        botoes = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok)

        botoes.accepted.connect(dialogo.accept)

        dialogo.conteudo_layout.addWidget(botoes)

        dialogo.exec()

    def mostrar_aviso(self, texto):

        dialogo = DialogoOverlay(self)

        dialogo.setWindowTitle("Atenção")
        dialogo.setDialogWidth(430)

        mensagem = QLabel("⚠  " + texto)
        mensagem.setWordWrap(True)

        mensagem.setStyleSheet("""
            font-size: 14px;
            padding: 10px;
        """)

        dialogo.conteudo_layout.addWidget(mensagem)

        botoes = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok)

        botoes.accepted.connect(dialogo.accept)

        dialogo.conteudo_layout.addWidget(botoes)

        dialogo.exec()

    # --------------------------------------------------
    # EXCLUIR EXEMPLAR
    # --------------------------------------------------

    def excluir_exemplar(self):

        linha = self.tabela.currentRow()

        if linha < 0:
            self.mostrar_aviso("Selecione um exemplar para excluir.")
            return

        exemplar_id = int(self.tabela.item(linha, 0).text())

        tombo = self.tabela.item(linha, 1).text()

        status = self.tabela.item(linha, 3).text()

        if status == "Emprestado":
            self.mostrar_aviso("Este exemplar está emprestado e não pode ser excluído.")
            return

        dialogo = DialogoOverlay(self)

        dialogo.setWindowTitle("Confirmar exclusão")
        dialogo.setDialogWidth(400)

        mensagem = QLabel(f"Deseja realmente excluir o exemplar:\n\n{tombo}?")

        mensagem.setWordWrap(True)
        mensagem.setAlignment(Qt.AlignmentFlag.AlignCenter)

        dialogo.conteudo_layout.addWidget(mensagem)

        botoes = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Yes | QDialogButtonBox.StandardButton.No
        )

        botoes.button(QDialogButtonBox.StandardButton.Yes).clicked.connect(
            dialogo.accept
        )

        botoes.button(QDialogButtonBox.StandardButton.No).clicked.connect(
            dialogo.reject
        )

        dialogo.conteudo_layout.addWidget(botoes)

        if dialogo.exec() != DialogoOverlay.Accepted:
            return

        resultado = self.repository.excluir(exemplar_id)

        if resultado:

            self.carregar_exemplares()

            self.mostrar_sucesso(f"Exemplar {tombo} excluído com sucesso!")

        else:

            self.mostrar_aviso(
                "Não foi possível excluir o exemplar. "
                "Verifique se ele está emprestado."
            )
