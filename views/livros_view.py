from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QDialog,
    QDialogButtonBox,
    QLineEdit,
    QToolButton,
    QMessageBox,
)

from repositories.livro_repository import LivroRepository
from views.formulario_livro import FormularioLivro
from views.janela_relatorios import JanelaRelatorios


class LivrosView(QWidget):

    def __init__(self, parent=None):

        super().__init__(parent)

        self.repository = LivroRepository()

        # Layout principal
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        # Título
        titulo = QLabel("Gerenciamento de Livros")

        titulo.setStyleSheet("""
            font-size: 24px;
            font-weight: bold;
            padding: 15px;
        """)

        layout.addWidget(titulo)

        # Barra de ferramentas
        barra_ferramentas = QHBoxLayout()

        # Botão Novo Livro
        btn_novo = QPushButton("Novo Livro")
        btn_novo.clicked.connect(self.novo_livro)

        # Botão Editar
        btn_editar = QPushButton("Editar")
        btn_editar.clicked.connect(self.editar_livro)

        # Botão Excluir
        btn_excluir = QPushButton("Excluir")
        btn_excluir.setObjectName("btnExcluir")
        btn_excluir.clicked.connect(self.excluir_livro)

        # Botão Emprestar / Devolver
        btn_status = QPushButton("Emprestar / Devolver")
        btn_status.clicked.connect(self.alternar_status_livro)

        # Campo de pesquisa
        self.campo_pesquisa = QLineEdit()
        self.campo_pesquisa.setObjectName("campoPesquisa")
        self.campo_pesquisa.setPlaceholderText("Digite título ou autor...")
        self.campo_pesquisa.returnPressed.connect(self.pesquisar_livros)

        # Botão de pesquisa
        self.btn_lupa = QToolButton()
        self.btn_lupa.setText("🔍")
        self.btn_lupa.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_lupa.clicked.connect(self.pesquisar_livros)

        layout_pesquisa = QHBoxLayout()
        layout_pesquisa.addWidget(self.campo_pesquisa)
        layout_pesquisa.addWidget(self.btn_lupa)

        # Botão Atualizar
        btn_atualizar = QPushButton("Atualizar")
        btn_atualizar.clicked.connect(self.limpar_pesquisa)

        # Botão Relatórios
        self.btn_relatorios = QPushButton("Relatórios")
        self.btn_relatorios.clicked.connect(self.abrir_relatorios)

        # Adicionando os botões
        barra_ferramentas.addWidget(btn_novo)
        barra_ferramentas.addWidget(btn_editar)
        barra_ferramentas.addWidget(btn_excluir)
        barra_ferramentas.addWidget(btn_status)
        barra_ferramentas.addLayout(layout_pesquisa)
        barra_ferramentas.addWidget(btn_atualizar)
        barra_ferramentas.addWidget(self.btn_relatorios)

        layout.addLayout(barra_ferramentas)

        # Tabela de livros
        self.tabela = QTableWidget()

        self.tabela.setAlternatingRowColors(True)

        self.tabela.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)

        self.tabela.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)

        self.tabela.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)

        self.tabela.verticalHeader().setVisible(False)

        self.tabela.setColumnCount(6)

        self.tabela.setHorizontalHeaderLabels(
            [
                "ID",
                "Título",
                "Autor",
                "ISBN",
                "Ano",
                "Status",
            ]
        )

        cabecalho = self.tabela.horizontalHeader()

        cabecalho.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        cabecalho.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)

        layout.addWidget(self.tabela, stretch=1)

        # Carregar livros
        self.carregar_livros()

    # --------------------------------------------------
    # Listagem
    # --------------------------------------------------

    def carregar_livros(self):

        livros = self.repository.listar()

        self.exibir_livros(livros)

    def exibir_livros(self, livros):

        self.tabela.setRowCount(len(livros))

        for linha, livro in enumerate(livros):

            self.tabela.setItem(linha, 0, QTableWidgetItem(str(livro.id)))

            self.tabela.setItem(linha, 1, QTableWidgetItem(livro.titulo))

            self.tabela.setItem(linha, 2, QTableWidgetItem(livro.autor))

            self.tabela.setItem(linha, 3, QTableWidgetItem(livro.isbn))

            self.tabela.setItem(linha, 4, QTableWidgetItem(livro.ano))

            # Formatação do status
            item_status = QTableWidgetItem(livro.status)

            item_status.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

            if livro.status == "Disponível":

                item_status.setBackground(QColor("#DCFCE7"))
                item_status.setForeground(QColor("#166534"))

            else:

                item_status.setBackground(QColor("#FFEDD5"))
                item_status.setForeground(QColor("#9A3412"))

            self.tabela.setItem(linha, 5, item_status)

        self.tabela.clearSelection()
        self.tabela.setCurrentCell(-1, -1)

    # --------------------------------------------------
    # Cadastro
    # --------------------------------------------------

    def novo_livro(self):

        formulario = FormularioLivro()

        if formulario.exec():

            livro = formulario.livro

            self.repository.adicionar(livro)

            self.carregar_livros()

            self.mostrar_sucesso("Livro cadastrado com sucesso!")

    # --------------------------------------------------
    # Edição
    # --------------------------------------------------

    def editar_livro(self):

        linha = self.tabela.currentRow()

        if linha < 0:
            self.mostrar_aviso("Selecione um livro para editar.")
            return

        livro_id = int(self.tabela.item(linha, 0).text())

        livros = self.repository.listar()

        livro = next((item for item in livros if item.id == livro_id), None)

        if not livro:
            return

        formulario = FormularioLivro(livro)

        if formulario.exec():

            self.repository.atualizar(formulario.livro)

            self.carregar_livros()

            self.mostrar_sucesso("Livro atualizado com sucesso!")

    # --------------------------------------------------
    # Exclusão
    # --------------------------------------------------

    def excluir_livro(self):

        linha = self.tabela.currentRow()

        if linha < 0:
            self.mostrar_aviso("Selecione um livro para excluir.")
            return

        livro_id = int(self.tabela.item(linha, 0).text())

        titulo = self.tabela.item(linha, 1).text()

        dialogo = QDialog(self)

        dialogo.setWindowTitle("Confirmar exclusão")
        dialogo.setFixedWidth(380)

        layout = QVBoxLayout(dialogo)

        mensagem = QLabel(f"Deseja realmente excluir o livro:\n\n{titulo}?")

        mensagem.setWordWrap(True)
        mensagem.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(mensagem)

        botoes = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Yes | QDialogButtonBox.StandardButton.No
        )

        botoes.accepted.connect(dialogo.accept)
        botoes.rejected.connect(dialogo.reject)

        layout.addWidget(botoes)

        resposta = dialogo.exec()

        if resposta == QDialog.DialogCode.Accepted:

            resultado = self.repository.excluir(livro_id)

            if resultado:

                self.carregar_livros()

                self.mostrar_sucesso("Livro excluído com sucesso!")

            else:

                QMessageBox.warning(
                    self, "Atenção", "Não foi possível excluir o livro."
                )

    # --------------------------------------------------
    # Pesquisa
    # --------------------------------------------------

    def pesquisar_livros(self):

        termo = self.campo_pesquisa.text().strip()

        if not termo:
            self.carregar_livros()
            return

        livros = self.repository.buscar(termo)

        self.exibir_livros(livros)

    def limpar_pesquisa(self):

        self.campo_pesquisa.clear()

        self.carregar_livros()

    # --------------------------------------------------
    # Empréstimo / Devolução
    # --------------------------------------------------

    def alternar_status_livro(self):

        linha = self.tabela.currentRow()

        if linha < 0:
            self.mostrar_aviso("Selecione um livro para emprestar ou devolver.")
            return

        livro_id = int(self.tabela.item(linha, 0).text())

        titulo = self.tabela.item(linha, 1).text()

        status_atual = self.tabela.item(linha, 5).text()

        resultado = self.repository.alternar_status(livro_id)

        if resultado:

            self.carregar_livros()

            if status_atual == "Disponível":

                self.mostrar_sucesso(f"O livro '{titulo}' foi emprestado com sucesso!")

            else:

                self.mostrar_sucesso(f"O livro '{titulo}' foi devolvido com sucesso!")

        else:

            QMessageBox.warning(
                self, "Atenção", "Não foi possível alterar o status do livro."
            )

    # --------------------------------------------------
    # Relatórios
    # --------------------------------------------------

    def abrir_relatorios(self):

        janela = JanelaRelatorios()
        janela.exec()

    # --------------------------------------------------
    # Mensagens
    # --------------------------------------------------

    def mostrar_sucesso(self, texto):

        dialogo = QDialog(self)

        dialogo.setWindowTitle("Operação concluída")
        dialogo.setFixedSize(430, 150)

        layout = QHBoxLayout(dialogo)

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

        botoes = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok)

        botoes.accepted.connect(dialogo.accept)

        layout.addWidget(botoes)

        dialogo.exec()

    def mostrar_aviso(self, texto):

        dialogo = QDialog(self)

        dialogo.setWindowTitle("Atenção")
        dialogo.setFixedSize(430, 150)

        layout = QHBoxLayout(dialogo)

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

        botoes = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok)

        botoes.accepted.connect(dialogo.accept)

        layout.addWidget(botoes)

        dialogo.exec()
