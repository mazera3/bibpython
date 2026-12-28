# views/editoras_view.py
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
    QComboBox,
)

from repositories.editora_repository import EditoraRepository
from views.formulario_editora import FormularioEditora
from utils.dialogo_overlay import DialogoOverlay


class EditorasView(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.repository = EditoraRepository()

        # Controle da paginação
        self.pagina_atual = 0
        self.itens_por_pagina = 20
        self.total_editoras = 0
        self.total_paginas = 1

        layout_principal = QVBoxLayout(self)

        titulo = QLabel("Gerenciamento de Editoras")
        titulo.setObjectName("tituloPrincipal")
        layout_principal.addWidget(titulo)

        # Barra de ferramentas
        barra = QHBoxLayout()

        self.btn_novo = QPushButton("Nova Editora")
        self.btn_novo.setObjectName("btnNovaEditora")

        self.btn_editar = QPushButton("Editar")
        self.btn_editar.setObjectName("btnEditarEditora")

        self.btn_excluir = QPushButton("Excluir")
        self.btn_excluir.setObjectName("btnExcluir")

        self.btn_atualizar = QPushButton("Atualizar")

        self.campo_pesquisa = QLineEdit()
        self.campo_pesquisa.setObjectName("campoPesquisa")
        self.campo_pesquisa.setPlaceholderText("Digite o nome da editora...")
        self.campo_pesquisa.returnPressed.connect(self.pesquisar_editoras)

        self.btn_pesquisar = QToolButton()
        self.btn_pesquisar.setText("🔍")
        self.btn_pesquisar.setToolTip("Pesquisar")

        barra.addWidget(self.btn_novo)
        barra.addWidget(self.btn_editar)
        barra.addWidget(self.btn_excluir)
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

        # --------------------------------------------------
        # Paginação
        # --------------------------------------------------

        barra_paginacao = QHBoxLayout()

        self.btn_primeira = QPushButton("<<")
        self.btn_primeira.clicked.connect(self.ir_primeira_pagina)

        self.btn_anterior = QPushButton("<")
        self.btn_anterior.clicked.connect(self.ir_pagina_anterior)

        self.label_pagina = QLabel("Página 1 de 1")

        self.btn_proxima = QPushButton(">")
        self.btn_proxima.clicked.connect(self.ir_proxima_pagina)

        self.btn_ultima = QPushButton(">>")
        self.btn_ultima.clicked.connect(self.ir_ultima_pagina)

        self.combo_limite = QComboBox()
        self.combo_limite.addItem("20 por página", 20)
        self.combo_limite.addItem("25 por página", 25)
        self.combo_limite.addItem("50 por página", 50)
        self.combo_limite.addItem("75 por página", 75)
        self.combo_limite.addItem("100 por página", 100)

        self.combo_limite.currentIndexChanged.connect(
            self.alterar_quantidade_por_pagina
        )

        barra_paginacao.addWidget(self.btn_primeira)
        barra_paginacao.addWidget(self.btn_anterior)
        barra_paginacao.addWidget(self.label_pagina)
        barra_paginacao.addWidget(self.btn_proxima)
        barra_paginacao.addWidget(self.btn_ultima)
        barra_paginacao.addStretch()
        barra_paginacao.addWidget(self.combo_limite)

        layout_principal.addLayout(barra_paginacao)

        # Eventos
        self.btn_novo.clicked.connect(self.novo_editora)
        self.btn_editar.clicked.connect(self.editar_editora)
        self.btn_excluir.clicked.connect(self.excluir_editora)
        self.btn_atualizar.clicked.connect(self.limpar_pesquisa)
        self.btn_pesquisar.clicked.connect(self.pesquisar_editoras)

        self.carregar_editoras()

    # Listagem paginada
    def carregar_editoras(self):

        termo = self.campo_pesquisa.text().strip()

        # Conta os registros
        if termo:
            self.total_editoras = self.repository.contar_busca(termo)
        else:
            self.total_editoras = self.repository.contar_todas()

        # Calcula o total de páginas
        self.total_paginas = max(
            1,
            (self.total_editoras + self.itens_por_pagina - 1) // self.itens_por_pagina,
        )

        # Garante que a página atual seja válida
        if self.pagina_atual >= self.total_paginas:
            self.pagina_atual = self.total_paginas - 1

        deslocamento = self.pagina_atual * self.itens_por_pagina

        # Carrega somente os registros da página
        if termo:
            editoras = self.repository.buscar_paginado(
                termo, self.itens_por_pagina, deslocamento
            )
        else:
            editoras = self.repository.listar_paginado(
                self.itens_por_pagina, deslocamento
            )

        self.exibir_editoras(editoras)

        self.atualizar_controles_paginacao()

    def exibir_editoras(self, editoras):

        self.tabela.setRowCount(0)

        for linha, editora in enumerate(editoras):

            self.tabela.insertRow(linha)

            self.tabela.setItem(linha, 0, QTableWidgetItem(str(editora.id)))

            self.tabela.setItem(linha, 1, QTableWidgetItem(editora.nome))

        self.tabela.clearSelection()
        self.tabela.setCurrentCell(-1, -1)

    def atualizar_controles_paginacao(self):

        self.label_pagina.setText(
            f"Página {self.pagina_atual + 1} de {self.total_paginas}"
            f"  |  {self.total_editoras} editoras"
        )

        self.btn_primeira.setEnabled(self.pagina_atual > 0)
        self.btn_anterior.setEnabled(self.pagina_atual > 0)

        self.btn_proxima.setEnabled(self.pagina_atual < self.total_paginas - 1)

        self.btn_ultima.setEnabled(self.pagina_atual < self.total_paginas - 1)

    # Seleção
    def obter_editora_selecionada(self):

        linhas = self.tabela.selectionModel().selectedRows()

        if not linhas:
            return None

        linha = linhas[0].row()

        item = self.tabela.item(linha, 0)

        if not item:
            return None

        id_editora = int(item.text())

        return self.repository.buscar(id_editora)

    # Pesquisa editora
    def pesquisar_editoras(self):

        self.pagina_atual = 0
        self.carregar_editoras()

    # Cadastro
    def novo_editora(self):

        formulario = FormularioEditora(parent=self)

        if formulario.exec() == DialogoOverlay.Accepted:

            try:
                self.repository.adicionar(formulario.editora)

                self.carregar_editoras()

                self.mostrar_sucesso("Editora cadastrada com sucesso!")

            except ValueError as erro:
                self.mostrar_aviso(str(erro))

            except Exception as erro:
                self.mostrar_aviso(f"Erro ao cadastrar editora:\n{erro}")

    # Edição
    def editar_editora(self):

        editora = self.obter_editora_selecionada()

        if not editora:
            self.mostrar_aviso("Selecione uma editora para editar.")
            return

        formulario = FormularioEditora(editora, self)

        if formulario.exec() == DialogoOverlay.Accepted:

            try:
                self.repository.atualizar(formulario.editora)

                self.carregar_editoras()

                self.mostrar_sucesso("Editora atualizada com sucesso!")

            except ValueError as erro:
                self.mostrar_aviso(str(erro))

            except Exception as erro:
                self.mostrar_aviso(f"Erro ao atualizar editora:\n{erro}")

    # Exclusão
    def excluir_editora(self):

        editora = self.obter_editora_selecionada()

        if not editora:
            self.mostrar_aviso("Selecione uma editora para excluir.")
            return

        dialogo = DialogoOverlay(self)

        dialogo.setWindowTitle("Confirmar exclusão")
        dialogo.setDialogWidth(380)

        mensagem = QLabel(f"Deseja realmente excluir a editora " f"'{editora.nome}'?")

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

        if resposta != DialogoOverlay.Accepted:
            return

        try:

            self.repository.excluir(editora.id)

            self.carregar_editoras()

            self.mostrar_sucesso("Editora excluída com sucesso!")

        except sqlite3.IntegrityError:

            self.mostrar_aviso(
                "Esta editora possui livros cadastrados. " "Não é possível excluí-la."
            )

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

    # métodos de navegação
    def ir_primeira_pagina(self):

        self.pagina_atual = 0
        self.carregar_editoras()

    def ir_pagina_anterior(self):

        if self.pagina_atual > 0:
            self.pagina_atual -= 1
            self.carregar_editoras()

    def ir_proxima_pagina(self):

        if self.pagina_atual < self.total_paginas - 1:
            self.pagina_atual += 1
            self.carregar_editoras()

    def ir_ultima_pagina(self):

        self.pagina_atual = self.total_paginas - 1
        self.carregar_editoras()

    def alterar_quantidade_por_pagina(self):

        self.itens_por_pagina = self.combo_limite.currentData()
        self.pagina_atual = 0
        self.carregar_editoras()

    def limpar_pesquisa(self):

        self.campo_pesquisa.clear()

        self.pagina_atual = 0
        self.carregar_editoras()
