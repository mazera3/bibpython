from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QDialogButtonBox,
    QLineEdit,
    QToolButton,
)

from repositories.leitor_repository import LeitorRepository
from views.formulario_leitor import FormularioLeitor
from utils.dialogo_overlay import DialogoOverlay


class LeitoresView(QWidget):

    def __init__(self, parent=None):

        super().__init__(parent)

        self.repository = LeitorRepository()

        # Layout principal
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        # Título
        titulo = QLabel("Gerenciamento de Leitores")

        titulo.setStyleSheet("""
            font-size: 24px;
            font-weight: bold;
            padding: 15px;
        """)

        layout.addWidget(titulo)

        # Barra de ferramentas
        barra_ferramentas = QHBoxLayout()

        # Botão Novo Leitor
        btn_novo = QPushButton("Novo Leitor")
        btn_novo.clicked.connect(self.novo_leitor)

        # Botão Editar
        btn_editar = QPushButton("Editar")
        btn_editar.setObjectName("btnEditar")
        btn_editar.clicked.connect(self.editar_leitor)

        # Botão Excluir
        btn_excluir = QPushButton("Excluir")
        btn_excluir.setObjectName("btnExcluir")
        btn_excluir.clicked.connect(self.excluir_leitor)

        # Campo de pesquisa
        self.campo_pesquisa = QLineEdit()
        self.campo_pesquisa.setObjectName("campoPesquisa")
        self.campo_pesquisa.setPlaceholderText("Digite nome ou matrícula...")
        self.campo_pesquisa.returnPressed.connect(self.pesquisar_leitores)

        # Botão de pesquisa
        self.btn_lupa = QToolButton()
        self.btn_lupa.setText("🔍")
        self.btn_lupa.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_lupa.clicked.connect(self.pesquisar_leitores)

        layout_pesquisa = QHBoxLayout()
        layout_pesquisa.addWidget(self.campo_pesquisa)
        layout_pesquisa.addWidget(self.btn_lupa)

        # Botão Atualizar
        btn_atualizar = QPushButton("Atualizar")
        btn_atualizar.clicked.connect(self.limpar_pesquisa)

        barra_ferramentas.addWidget(btn_novo)
        barra_ferramentas.addWidget(btn_editar)
        barra_ferramentas.addWidget(btn_excluir)
        barra_ferramentas.addLayout(layout_pesquisa)
        barra_ferramentas.addWidget(btn_atualizar)

        layout.addLayout(barra_ferramentas)

        # Tabela de leitores
        self.tabela = QTableWidget()

        self.tabela.setAlternatingRowColors(True)

        self.tabela.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)

        self.tabela.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)

        self.tabela.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)

        self.tabela.verticalHeader().setVisible(False)

        self.tabela.setColumnCount(7)

        self.tabela.setHorizontalHeaderLabels(
            [
                "ID",
                "Nome Completo",
                "Matrícula",
                "E-mail",
                "Telefone",
                "Data de Nascimento",
                "sexo",
            ]
        )

        cabecalho = self.tabela.horizontalHeader()

        cabecalho.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        cabecalho.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)

        layout.addWidget(self.tabela, stretch=1)

        # Carregar leitores
        self.carregar_leitores()

    # --------------------------------------------------
    # Listagem
    # --------------------------------------------------

    def carregar_leitores(self):

        leitores = self.repository.listar()

        self.exibir_leitores(leitores)

    def exibir_leitores(self, leitores):

        self.tabela.setRowCount(len(leitores))

        for linha, leitor in enumerate(leitores):

            self.tabela.setItem(linha, 0, QTableWidgetItem(str(leitor.id)))

            self.tabela.setItem(linha, 1, QTableWidgetItem(leitor.nome))

            self.tabela.setItem(linha, 2, QTableWidgetItem(leitor.matricula))

            self.tabela.setItem(linha, 3, QTableWidgetItem(leitor.email))

            self.tabela.setItem(linha, 4, QTableWidgetItem(leitor.telefone))

            self.tabela.setItem(linha, 5, QTableWidgetItem(leitor.data or ""))

            self.tabela.setItem(linha, 6, QTableWidgetItem(leitor.sexo))

        self.tabela.clearSelection()
        self.tabela.setCurrentCell(-1, -1)

    # --------------------------------------------------
    # Cadastro
    # --------------------------------------------------

    def novo_leitor(self):

        formulario = FormularioLeitor(parent=self)

        if formulario.exec() == DialogoOverlay.Accepted:

            try:

                self.repository.adicionar(formulario.leitor)

                self.carregar_leitores()

                self.mostrar_sucesso("Leitor cadastrado com sucesso!")

            except ValueError as erro:

                self.mostrar_aviso(str(erro))

            except Exception as erro:

                self.mostrar_aviso(f"Não foi possível cadastrar o leitor.\n\n{erro}")

    # --------------------------------------------------
    # Edição
    # --------------------------------------------------

    def editar_leitor(self):

        linha = self.tabela.currentRow()

        if linha < 0:
            self.mostrar_aviso("Selecione um leitor para editar.")
            return

        leitor_id = int(self.tabela.item(linha, 0).text())

        leitores = self.repository.listar()

        leitor = next((item for item in leitores if item.id == leitor_id), None)

        if not leitor:
            return

        formulario = FormularioLeitor(leitor, self)

        if formulario.exec() == DialogoOverlay.Accepted:

            try:

                self.repository.atualizar(formulario.leitor)

                self.carregar_leitores()

                self.mostrar_sucesso("Leitor atualizado com sucesso!")

            except ValueError as erro:

                self.mostrar_aviso(str(erro))

            except Exception as erro:

                self.mostrar_aviso(f"Não foi possível atualizar o leitor.\n\n{erro}")

    # --------------------------------------------------
    # Exclusão
    # --------------------------------------------------

    def excluir_leitor(self):

        linha = self.tabela.currentRow()

        if linha < 0:
            self.mostrar_aviso("Selecione um leitor para excluir.")
            return

        leitor_id = int(self.tabela.item(linha, 0).text())

        nome = self.tabela.item(linha, 1).text()

        dialogo = DialogoOverlay(self)

        dialogo.setWindowTitle("Confirmar exclusão")
        dialogo.setDialogWidth(380)

        mensagem = QLabel(f"Deseja realmente excluir o leitor:\n\n{nome}?")

        mensagem.setWordWrap(True)
        mensagem.setAlignment(Qt.AlignmentFlag.AlignCenter)

        dialogo.conteudo_layout.addWidget(mensagem)

        botoes = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Yes | QDialogButtonBox.StandardButton.No
        )

        botoes.accepted.connect(dialogo.accept)
        botoes.rejected.connect(dialogo.reject)

        dialogo.conteudo_layout.addWidget(botoes)

        resposta = dialogo.exec()

        if resposta == DialogoOverlay.Accepted:

            resultado = self.repository.excluir(leitor_id)

            if resultado:

                self.carregar_leitores()

                self.mostrar_sucesso("Leitor excluído com sucesso!")

            else:

                self.mostrar_aviso("Não foi possível excluir o leitor.")

    # --------------------------------------------------
    # Pesquisa
    # --------------------------------------------------

    def pesquisar_leitores(self):

        termo = self.campo_pesquisa.text().strip()

        if not termo:
            self.carregar_leitores()
            return

        leitores = self.repository.buscar(termo)

        self.exibir_leitores(leitores)

    def limpar_pesquisa(self):

        self.campo_pesquisa.clear()

        self.carregar_leitores()

    # --------------------------------------------------
    # Mensagens
    # --------------------------------------------------

    def mostrar_sucesso(self, texto):

        dialogo = DialogoOverlay(self)

        dialogo.setWindowTitle("Operação concluída")
        dialogo.setDialogWidth(430)

        layout = QHBoxLayout()

        icone = QLabel("✔")

        icone.setStyleSheet("""
            QLabel {
                color: #16a34a;
                font-size: 32px;
                font-weight: bold;
                min-width: 45px;
            }
        """)

        layout.addWidget(icone)

        mensagem = QLabel(texto)
        mensagem.setWordWrap(True)

        mensagem.setAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        )

        layout.addWidget(mensagem, 1)

        dialogo.conteudo_layout.addLayout(layout)

        botoes = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok)

        botoes.accepted.connect(dialogo.accept)

        dialogo.conteudo_layout.addWidget(botoes)

        dialogo.exec()

    def mostrar_aviso(self, texto):

        dialogo = DialogoOverlay(self)

        dialogo.setWindowTitle("Atenção")
        dialogo.setDialogWidth(430)

        layout = QHBoxLayout()

        icone = QLabel("⚠")

        icone.setStyleSheet("""
            QLabel {
                color: #D97706;
                font-size: 32px;
                font-weight: bold;
                min-width: 45px;
            }
        """)

        layout.addWidget(icone)

        mensagem = QLabel(texto)
        mensagem.setWordWrap(True)

        mensagem.setAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        )

        layout.addWidget(mensagem, 1)

        dialogo.conteudo_layout.addLayout(layout)

        botoes = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok)

        botoes.accepted.connect(dialogo.accept)

        dialogo.conteudo_layout.addWidget(botoes)

        dialogo.exec()
