import sqlite3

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
    QLineEdit,
    QToolButton,
    QDialogButtonBox,
)

from repositories.tipo_repository import TipoRepository
from views.formulario_tipo import FormularioTipo
from utils.dialogo_overlay import DialogoOverlay


class TiposView(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.repository = TipoRepository()

        layout_principal = QVBoxLayout(self)

        # Título
        titulo = QLabel("Gerenciamento de Tipos")
        titulo.setStyleSheet("font-size: 24px; font-weight: bold; padding: 15px;")
        layout_principal.addWidget(titulo)

        # Barra de ferramentas
        barra = QHBoxLayout()

        self.btn_novo = QPushButton("Novo Tipo")

        self.btn_editar = QPushButton("Editar")
        self.btn_editar.setObjectName("btnEditar")

        self.btn_excluir = QPushButton("Excluir")
        self.btn_excluir.setObjectName("btnExcluir")

        self.btn_atualizar = QPushButton("Atualizar")

        self.campo_pesquisa = QLineEdit()
        self.campo_pesquisa.setObjectName("campoPesquisa")
        self.campo_pesquisa.setPlaceholderText("Digite o nome do tipo...")

        self.btn_pesquisar = QToolButton()
        self.btn_pesquisar.setText("🔍")
        self.btn_pesquisar.setToolTip("Pesquisar")

        barra.addWidget(self.btn_novo)
        barra.addWidget(self.btn_editar)
        barra.addWidget(self.btn_excluir)
        barra.addStretch()
        barra.addWidget(self.campo_pesquisa)
        barra.addWidget(self.btn_pesquisar)
        barra.addWidget(self.btn_atualizar)

        layout_principal.addLayout(barra)

        # Tabela
        self.tabela = QTableWidget()
        self.tabela.setColumnCount(2)
        self.tabela.setHorizontalHeaderLabels(["ID", "Nome"])

        self.tabela.setAlternatingRowColors(True)
        self.tabela.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tabela.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.tabela.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tabela.verticalHeader().setVisible(False)

        cabecalho = self.tabela.horizontalHeader()
        cabecalho.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        cabecalho.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)

        layout_principal.addWidget(self.tabela)

        # Eventos
        self.btn_novo.clicked.connect(self.novo_tipo)
        self.btn_editar.clicked.connect(self.editar_tipo)
        self.btn_excluir.clicked.connect(self.excluir_tipo)
        self.btn_atualizar.clicked.connect(self.limpar_pesquisa)
        self.btn_pesquisar.clicked.connect(self.pesquisar_tipos)
        self.campo_pesquisa.returnPressed.connect(self.pesquisar_tipos)

        self.carregar_tipos()

    # --------------------------------------------------
    # Listagem
    # --------------------------------------------------

    def carregar_tipos(self):

        tipos = self.repository.listar()

        self.exibir_tipos(tipos)

    def exibir_tipos(self, tipos):

        self.tabela.setRowCount(0)

        for linha, tipo in enumerate(tipos):

            self.tabela.insertRow(linha)

            self.tabela.setItem(linha, 0, QTableWidgetItem(str(tipo.id)))

            self.tabela.setItem(linha, 1, QTableWidgetItem(tipo.nome))

        self.tabela.clearSelection()
        self.tabela.setCurrentCell(-1, -1)

    # --------------------------------------------------
    # Cadastro
    # --------------------------------------------------

    def novo_tipo(self):

        formulario = FormularioTipo(parent=self)

        if formulario.exec() == DialogoOverlay.Accepted:

            try:
                self.repository.adicionar(formulario.tipo)

                self.carregar_tipos()

                self.mostrar_sucesso("Tipo cadastrado com sucesso!")

            except ValueError as erro:
                self.mostrar_aviso(str(erro))

            except Exception as erro:
                self.mostrar_aviso(f"Erro ao cadastrar tipo:\n{erro}")

    # --------------------------------------------------
    # Edição
    # --------------------------------------------------

    def editar_tipo(self):

        tipo = self.obter_tipo_selecionado()

        if not tipo:
            self.mostrar_aviso("Selecione um tipo para editar.")
            return

        formulario = FormularioTipo(tipo, self)

        if formulario.exec() == DialogoOverlay.Accepted:

            try:
                self.repository.atualizar(formulario.tipo)

                self.carregar_tipos()

                self.mostrar_sucesso("Tipo atualizado com sucesso!")

            except ValueError as erro:
                self.mostrar_aviso(str(erro))

            except Exception as erro:
                self.mostrar_aviso(f"Erro ao atualizar tipo:\n{erro}")

    # --------------------------------------------------
    # Exclusão
    # --------------------------------------------------

    def excluir_tipo(self):

        tipo = self.obter_tipo_selecionado()

        if not tipo:
            self.mostrar_aviso("Selecione um tipo para excluir.")
            return

        dialogo = DialogoOverlay(self)

        dialogo.setWindowTitle("Confirmar exclusão")
        dialogo.setDialogWidth(380)

        mensagem = QLabel(f"Deseja realmente excluir o tipo '{tipo.nome}'?")
        mensagem.setWordWrap(True)
        mensagem.setAlignment(Qt.AlignmentFlag.AlignCenter)

        dialogo.conteudo_layout.addWidget(mensagem)

        botoes = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Yes | QDialogButtonBox.StandardButton.No
        )

        botoes.accepted.connect(dialogo.accept)
        botoes.rejected.connect(dialogo.reject)

        dialogo.conteudo_layout.addWidget(botoes)

        if dialogo.exec() != DialogoOverlay.Accepted:
            return

        try:

            resultado = self.repository.excluir(tipo.id)

            if resultado:
                self.carregar_tipos()
                self.mostrar_sucesso("Tipo excluído com sucesso!")

        except sqlite3.IntegrityError:

            self.mostrar_aviso(
                "Este tipo possui livros cadastrados. " "Não é possível excluí-lo."
            )

    # --------------------------------------------------
    # Seleção
    # --------------------------------------------------

    def obter_tipo_selecionado(self):

        linhas = self.tabela.selectionModel().selectedRows()

        if not linhas:
            return None

        linha = linhas[0].row()

        item = self.tabela.item(linha, 0)

        if not item:
            return None

        id_tipo = int(item.text())

        return self.repository.buscar(id_tipo)

    # --------------------------------------------------
    # Pesquisa
    # --------------------------------------------------

    def pesquisar_tipos(self):

        termo = self.campo_pesquisa.text().strip()

        if not termo:
            self.carregar_tipos()
            return

        tipos = self.repository.buscar_por_nome(termo)

        self.exibir_tipos(tipos)

    def limpar_pesquisa(self):

        self.campo_pesquisa.clear()

        self.carregar_tipos()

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
