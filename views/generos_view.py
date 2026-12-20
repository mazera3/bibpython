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

from repositories.genero_repository import GeneroRepository
from views.formulario_genero import FormularioGenero
from utils.dialogo_overlay import DialogoOverlay


class GenerosView(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.repository = GeneroRepository()

        layout_principal = QVBoxLayout(self)

        # Título
        titulo = QLabel("Gerenciamento de Gêneros")
        titulo.setStyleSheet("font-size: 24px; font-weight: bold; padding: 15px;")
        layout_principal.addWidget(titulo)

        # Barra de ferramentas
        barra = QHBoxLayout()

        self.btn_novo = QPushButton("Novo Gênero")

        self.btn_editar = QPushButton("Editar")
        self.btn_editar.setObjectName("btnEditar")

        self.btn_excluir = QPushButton("Excluir")
        self.btn_excluir.setObjectName("btnExcluir")

        self.btn_atualizar = QPushButton("Atualizar")

        self.campo_pesquisa = QLineEdit()
        self.campo_pesquisa.setObjectName("campoPesquisa")
        self.campo_pesquisa.setPlaceholderText("Digite o nome do gênero...")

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
        self.tabela.setColumnCount(3)

        self.tabela.setHorizontalHeaderLabels(["ID", "Nome", "Descrição"])

        self.tabela.setAlternatingRowColors(True)
        self.tabela.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tabela.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.tabela.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tabela.verticalHeader().setVisible(False)

        # Cabeçalho
        cabecalho = self.tabela.horizontalHeader()
        cabecalho.setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        cabecalho.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        cabecalho.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        cabecalho.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)

        layout_principal.addWidget(self.tabela)

        # Eventos
        self.btn_novo.clicked.connect(self.novo_genero)
        self.btn_editar.clicked.connect(self.editar_genero)
        self.btn_excluir.clicked.connect(self.excluir_genero)
        self.btn_atualizar.clicked.connect(self.limpar_pesquisa)
        self.btn_pesquisar.clicked.connect(self.pesquisar_generos)
        self.campo_pesquisa.returnPressed.connect(self.pesquisar_generos)

        self.carregar_generos()

    # --------------------------------------------------
    # Listagem
    # --------------------------------------------------

    def carregar_generos(self):

        generos = self.repository.listar()

        self.exibir_generos(generos)

    def exibir_generos(self, generos):

        self.tabela.setRowCount(0)

        for linha, genero in enumerate(generos):

            self.tabela.insertRow(linha)

            self.tabela.setItem(linha, 0, QTableWidgetItem(str(genero.id)))

            self.tabela.setItem(linha, 1, QTableWidgetItem(genero.nome))

            self.tabela.setItem(linha, 2, QTableWidgetItem(genero.descricao or ""))

        self.tabela.clearSelection()
        self.tabela.setCurrentCell(-1, -1)

    # --------------------------------------------------
    # Cadastro
    # --------------------------------------------------

    def novo_genero(self):

        formulario = FormularioGenero(parent=self)

        if formulario.exec() == DialogoOverlay.Accepted:

            try:
                self.repository.adicionar(formulario.genero)

                self.carregar_generos()

                self.mostrar_sucesso("Gênero cadastrado com sucesso!")

            except ValueError as erro:
                self.mostrar_aviso(str(erro))

            except Exception as erro:
                self.mostrar_aviso(f"Erro ao cadastrar gênero:\n{erro}")

    # --------------------------------------------------
    # Edição
    # --------------------------------------------------

    def editar_genero(self):

        genero = self.obter_genero_selecionado()

        if not genero:
            self.mostrar_aviso("Selecione um gênero para editar.")
            return

        formulario = FormularioGenero(genero, self)

        if formulario.exec() == DialogoOverlay.Accepted:

            try:
                self.repository.atualizar(formulario.genero)

                self.carregar_generos()

                self.mostrar_sucesso("Gênero atualizado com sucesso!")

            except ValueError as erro:
                self.mostrar_aviso(str(erro))

            except Exception as erro:
                self.mostrar_aviso(f"Erro ao atualizar gênero:\n{erro}")

    # --------------------------------------------------
    # Exclusão
    # --------------------------------------------------

    def excluir_genero(self):

        genero = self.obter_genero_selecionado()

        if not genero:
            self.mostrar_aviso("Selecione um gênero para excluir.")
            return

        dialogo = DialogoOverlay(self)

        dialogo.setWindowTitle("Confirmar exclusão")
        dialogo.setDialogWidth(380)

        mensagem = QLabel(f"Deseja realmente excluir o gênero '{genero.nome}'?")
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

            resultado = self.repository.excluir(genero.id)

            if resultado:
                self.carregar_generos()
                self.mostrar_sucesso("Gênero excluído com sucesso!")

        except sqlite3.IntegrityError:

            self.mostrar_aviso(
                "Este gênero possui livros cadastrados. " "Não é possível excluí-lo."
            )

    # --------------------------------------------------
    # Seleção
    # --------------------------------------------------

    def obter_genero_selecionado(self):

        linhas = self.tabela.selectionModel().selectedRows()

        if not linhas:
            return None

        linha = linhas[0].row()

        item = self.tabela.item(linha, 0)

        if not item:
            return None

        id_genero = int(item.text())

        return self.repository.buscar(id_genero)

    # --------------------------------------------------
    # Pesquisa
    # --------------------------------------------------

    def pesquisar_generos(self):

        termo = self.campo_pesquisa.text().strip()

        if not termo:
            self.carregar_generos()
            return

        generos = self.repository.buscar_por_nome(termo)

        self.exibir_generos(generos)

    def limpar_pesquisa(self):

        self.campo_pesquisa.clear()

        self.carregar_generos()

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
