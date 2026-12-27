from datetime import date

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
    QDialogButtonBox,
    QComboBox,
    QLineEdit,
)

from repositories.emprestimo_repository import EmprestimoRepository
from views.formulario_emprestimo import FormularioEmprestimo
from utils.dialogo_overlay import DialogoOverlay


class EmprestimosView(QWidget):

    def __init__(self, parent=None):

        super().__init__(parent)

        self.repository = EmprestimoRepository()
        self.emprestimos = []

        # Layout principal
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        # --------------------------------------------------
        # TÍTULO
        # --------------------------------------------------

        titulo = QLabel("Gerenciamento de Empréstimos")

        titulo.setStyleSheet("""
            font-size: 24px;
            font-weight: bold;
            padding: 15px;
        """)

        layout.addWidget(titulo)

        # --------------------------------------------------
        # BARRA DE FERRAMENTAS
        # --------------------------------------------------

        barra_ferramentas = QHBoxLayout()

        # Novo empréstimo
        btn_novo = QPushButton("Novo Empréstimo")
        btn_novo.clicked.connect(self.novo_emprestimo)

        # Registrar devolução
        self.btn_devolucao = QPushButton("Registrar Devolução")
        self.btn_devolucao.clicked.connect(self.registrar_devolucao)

        # Excluir devolvidos
        btn_excluir_devolvidos = QPushButton("Excluir Devolvidos")
        btn_excluir_devolvidos.setObjectName("btnExcluir")
        btn_excluir_devolvidos.clicked.connect(self.excluir_devolvidos)

        # Filtro
        self.combo_filtro = QComboBox()

        self.combo_filtro.addItems(
            [
                "Todos",
                "Ativos",
                "Atrasados",
                "Devolvidos",
            ]
        )

        # Pesquisa
        self.campo_pesquisa = QLineEdit()

        self.campo_pesquisa.setObjectName("campoPesquisa")

        self.campo_pesquisa.setPlaceholderText(
            "Pesquisar por livro, tombo ou leitor..."
        )

        self.campo_pesquisa.setClearButtonEnabled(True)

        self.campo_pesquisa.textChanged.connect(self.aplicar_filtro)

        self.combo_filtro.currentIndexChanged.connect(self.aplicar_filtro)

        # Atualizar
        btn_atualizar = QPushButton("Atualizar")
        btn_atualizar.clicked.connect(self.restaurar_tela)

        barra_ferramentas.addWidget(btn_novo)
        barra_ferramentas.addWidget(self.btn_devolucao)
        barra_ferramentas.addWidget(self.campo_pesquisa, 1)
        barra_ferramentas.addStretch()
        barra_ferramentas.addWidget(QLabel("Situação:"))
        barra_ferramentas.addWidget(self.combo_filtro)
        barra_ferramentas.addWidget(btn_atualizar)
        barra_ferramentas.addWidget(btn_excluir_devolvidos)

        layout.addLayout(barra_ferramentas)

        # --------------------------------------------------
        # TABELA
        # --------------------------------------------------

        self.tabela = QTableWidget()

        self.tabela.setAlternatingRowColors(True)

        self.tabela.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)

        self.tabela.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)

        self.tabela.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)

        self.tabela.verticalHeader().setVisible(False)

        self.tabela.setColumnCount(8)

        self.tabela.setHorizontalHeaderLabels(
            [
                "ID",
                "tombo",
                "Livro",
                "Autor",
                "Leitor",
                "Empréstimo",
                "Devolução",
                "Situação",
            ]
        )

        cabecalho = self.tabela.horizontalHeader()

        cabecalho.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        cabecalho.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)

        layout.addWidget(self.tabela, stretch=1)

        # Carregar dados
        self.carregar_emprestimos()

    # --------------------------------------------------
    # CARREGAR EMPRÉSTIMOS
    # --------------------------------------------------

    def carregar_emprestimos(self):

        self.emprestimos = self.repository.listar()

        self.aplicar_filtro()

    # --------------------------------------------------
    # FILTROS E PESQUISA
    # --------------------------------------------------

    def aplicar_filtro(self):

        filtro = self.combo_filtro.currentText()

        pesquisa = self.campo_pesquisa.text().strip().casefold()

        emprestimos_filtrados = []

        for item in self.emprestimos:

            # ------------------------------------------
            # FILTRO POR SITUAÇÃO
            # ------------------------------------------

            if filtro == "Ativos":

                if not item.ativo or item.atrasado:
                    continue

            elif filtro == "Atrasados":

                if not item.atrasado:
                    continue

            elif filtro == "Devolvidos":

                if item.ativo:
                    continue

            # ------------------------------------------
            # PESQUISA
            # ------------------------------------------

            if pesquisa:

                campos = [
                    str(item.livro_titulo or ""),
                    str(item.tombo or ""),
                    str(item.leitor_nome or ""),
                    str(item.livro_autor or ""),
                ]

                encontrado = any(pesquisa in campo.casefold() for campo in campos)

                if not encontrado:
                    continue

            emprestimos_filtrados.append(item)

        self.exibir_emprestimos(emprestimos_filtrados)

    # --------------------------------------------------
    # EXIBIR EMPRÉSTIMOS
    # --------------------------------------------------

    def exibir_emprestimos(self, emprestimos):

        self.tabela.setRowCount(len(emprestimos))

        for linha, emprestimo in enumerate(emprestimos):

            self.tabela.setItem(linha, 0, QTableWidgetItem(str(emprestimo.id)))

            self.tabela.setItem(linha, 1, QTableWidgetItem(str(emprestimo.tombo)))

            self.tabela.setItem(linha, 2, QTableWidgetItem(emprestimo.livro_titulo))

            self.tabela.setItem(linha, 3, QTableWidgetItem(emprestimo.livro_autor))

            self.tabela.setItem(linha, 4, QTableWidgetItem(emprestimo.leitor_nome))

            self.tabela.setItem(
                linha,
                5,
                QTableWidgetItem(self.formatar_data(emprestimo.data_emprestimo)),
            )

            self.tabela.setItem(
                linha,
                6,
                QTableWidgetItem(
                    self.formatar_data(emprestimo.data_devolucao)
                    if emprestimo.data_devolucao
                    else "-"
                ),
            )

            # Situação
            if not emprestimo.ativo:

                situacao = "Devolvido"
                fundo = "#DCFCE7"
                texto = "#166534"

            elif emprestimo.atrasado:

                situacao = "Atrasado"
                fundo = "#FEE2E2"
                texto = "#991B1B"

            else:

                situacao = "Ativo"
                fundo = "#DBEAFE"
                texto = "#1E40AF"

            item_situacao = QTableWidgetItem(situacao)

            item_situacao.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

            item_situacao.setBackground(QColor(fundo))
            item_situacao.setForeground(QColor(texto))

            self.tabela.setItem(linha, 7, item_situacao)

        self.tabela.clearSelection()
        self.tabela.setCurrentCell(-1, -1)

    # --------------------------------------------------
    # FORMATAR DATA
    # --------------------------------------------------

    def formatar_data(self, valor):

        if not valor:
            return ""

        try:
            return date.fromisoformat(valor).strftime("%d/%m/%Y")

        except ValueError:
            return valor

    # --------------------------------------------------
    # NOVO EMPRÉSTIMO
    # --------------------------------------------------

    def novo_emprestimo(self):

        formulario = FormularioEmprestimo(self)

        if formulario.exec() == DialogoOverlay.Accepted:

            try:

                self.repository.adicionar(formulario.emprestimo)

                self.carregar_emprestimos()

                self.mostrar_sucesso("Empréstimo registrado com sucesso!")

            except ValueError as erro:

                self.mostrar_aviso(str(erro))

    # --------------------------------------------------
    # REGISTRAR DEVOLUÇÃO
    # --------------------------------------------------

    def registrar_devolucao(self):

        linha = self.tabela.currentRow()

        if linha < 0:

            self.mostrar_aviso("Selecione um empréstimo para registrar a devolução.")

            return

        emprestimo_id = int(self.tabela.item(linha, 0).text())

        emprestimo = next(
            (item for item in self.emprestimos if item.id == emprestimo_id),
            None,
        )

        if not emprestimo:
            return

        if not emprestimo.ativo:

            self.mostrar_aviso("Este empréstimo já foi devolvido.")

            return

        # --------------------------------------------------
        # CONFIRMAÇÃO DE DEVOLUÇÃO
        # --------------------------------------------------

        dialogo = DialogoOverlay(self)

        dialogo.setWindowTitle("Confirmar devolução")
        dialogo.setDialogWidth(500)

        mensagem = QLabel(
            f"Confirmar a devolução do livro:\n\n"
            f"{emprestimo.livro_titulo}\n"
            f"Autor: {emprestimo.livro_autor}\n\n"
            f"Leitor: {emprestimo.leitor_nome}"
        )

        mensagem.setWordWrap(True)
        mensagem.setMinimumWidth(400)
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

        resposta = dialogo.exec()

        if resposta == DialogoOverlay.Accepted:

            resultado = self.repository.registrar_devolucao(emprestimo_id)

            if resultado:

                self.carregar_emprestimos()

                self.mostrar_sucesso("Devolução registrada com sucesso!")

            else:

                self.mostrar_aviso("Não foi possível registrar a devolução.")

    #
    # --------------------------------------------------
    # EXCLUIR EMPRÉSTIMOS DEVOLVIDOS
    # --------------------------------------------------

    def excluir_devolvidos(self):

        devolvidos = [item for item in self.emprestimos if not item.ativo]

        if not devolvidos:

            self.mostrar_aviso("Não existem empréstimos devolvidos para excluir.")

            return

        dialogo = DialogoOverlay(self)

        dialogo.setWindowTitle("Excluir empréstimos devolvidos")
        dialogo.setDialogWidth(400)

        mensagem = QLabel(
            f"Existem {len(devolvidos)} empréstimos devolvidos.\n\n"
            "Deseja realmente excluir esses registros do histórico?"
        )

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

        quantidade = self.repository.excluir_devolvidos()

        self.restaurar_tela()

        self.mostrar_sucesso(f"{quantidade} empréstimos devolvidos foram excluídos.")

    # --------------------------------------------------
    # RESTAURAR TELA
    # --------------------------------------------------

    def restaurar_tela(self):

        # Limpar pesquisa
        self.campo_pesquisa.clear()

        # Restaurar filtro
        self.combo_filtro.setCurrentIndex(0)

        # Limpar seleção da tabela
        self.tabela.clearSelection()
        self.tabela.setCurrentCell(-1, -1)

        # Recarregar empréstimos
        self.carregar_emprestimos()

    # --------------------------------------------------
    # MENSAGENS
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
