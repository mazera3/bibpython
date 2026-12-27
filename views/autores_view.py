# views/autores_view.py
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
    QDialog,
    QDialogButtonBox,
    QLineEdit,
    QToolButton,
    QMessageBox,
    QComboBox,
)

from repositories.autor_repository import AutorRepository
from views.formulario_autor import FormularioAutor
from utils.dialogo_overlay import DialogoOverlay


class AutoresView(QWidget):

    def __init__(self, parent=None):

        super().__init__(parent)

        self.repository = AutorRepository()

        # Controle da paginação
        self.pagina_atual = 0
        self.itens_por_pagina = 20
        self.total_autores = 0
        self.total_paginas = 1

        # Layout principal
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        # Título
        titulo = QLabel("Gerenciamento de Autores")

        titulo.setStyleSheet("""
            font-size: 24px;
            font-weight: bold;
            padding: 15px;
        """)

        layout.addWidget(titulo)

        # Barra de ferramentas
        barra_ferramentas = QHBoxLayout()

        # Novo
        btn_novo = QPushButton("Novo Autor")
        btn_novo.clicked.connect(self.novo_autor)

        # Editar
        btn_editar = QPushButton("Editar")
        btn_editar.setObjectName("btnEditar")
        btn_editar.clicked.connect(self.editar_autor)

        # Excluir
        btn_excluir = QPushButton("Excluir")
        btn_excluir.setObjectName("btnExcluir")
        btn_excluir.clicked.connect(self.excluir_autor)

        # Pesquisa
        self.campo_pesquisa = QLineEdit()
        self.campo_pesquisa.setObjectName("campoPesquisa")
        self.campo_pesquisa.setPlaceholderText("Digite o nome do autor...")
        self.campo_pesquisa.returnPressed.connect(self.pesquisar_autores)

        self.btn_lupa = QToolButton()
        self.btn_lupa.setText("🔍")
        self.btn_lupa.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_lupa.clicked.connect(self.pesquisar_autores)

        layout_pesquisa = QHBoxLayout()
        layout_pesquisa.addWidget(self.campo_pesquisa)
        layout_pesquisa.addWidget(self.btn_lupa)

        # Atualizar
        btn_atualizar = QPushButton("Atualizar")
        btn_atualizar.clicked.connect(self.limpar_pesquisa)

        barra_ferramentas.addWidget(btn_novo)
        barra_ferramentas.addWidget(btn_editar)
        barra_ferramentas.addWidget(btn_excluir)
        barra_ferramentas.addLayout(layout_pesquisa)
        barra_ferramentas.addWidget(btn_atualizar)

        layout.addLayout(barra_ferramentas)

        # Tabela
        self.tabela = QTableWidget()

        self.tabela.setAlternatingRowColors(True)

        self.tabela.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)

        self.tabela.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)

        self.tabela.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)

        self.tabela.verticalHeader().setVisible(False)

        self.tabela.setColumnCount(2)

        self.tabela.setHorizontalHeaderLabels(["ID", "Nome"])

        cabecalho = self.tabela.horizontalHeader()

        cabecalho.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        cabecalho.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)

        layout.addWidget(self.tabela, stretch=1)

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

        layout.addLayout(barra_paginacao)

        self.carregar_autores()

    # --------------------------------------------------
    # Listagem
    # --------------------------------------------------

    def carregar_autores(self):

        termo = self.campo_pesquisa.text().strip()

        # Conta os registros
        if termo:
            self.total_autores = self.repository.contar_busca(termo)
        else:
            self.total_autores = self.repository.contar_todos()

        # Calcula o total de páginas
        self.total_paginas = max(
            1, (self.total_autores + self.itens_por_pagina - 1) // self.itens_por_pagina
        )

        # Garante que a página atual seja válida
        if self.pagina_atual >= self.total_paginas:
            self.pagina_atual = self.total_paginas - 1

        deslocamento = self.pagina_atual * self.itens_por_pagina

        # Carrega somente os registros da página
        if termo:
            autores = self.repository.buscar_paginado(
                termo, self.itens_por_pagina, deslocamento
            )
        else:
            autores = self.repository.listar_paginado(
                self.itens_por_pagina, deslocamento
            )

        self.exibir_autores(autores)

        self.atualizar_controles_paginacao()

    def exibir_autores(self, autores):

        self.tabela.setRowCount(len(autores))

        for linha, autor in enumerate(autores):

            self.tabela.setItem(linha, 0, QTableWidgetItem(str(autor.id)))

            self.tabela.setItem(linha, 1, QTableWidgetItem(autor.nome))

        self.tabela.clearSelection()
        self.tabela.setCurrentCell(-1, -1)

    # --------------------------------------------------
    # Cadastro
    # --------------------------------------------------

    def novo_autor(self):

        formulario = FormularioAutor(parent=self)

        if formulario.exec() == DialogoOverlay.Accepted:

            try:
                self.repository.adicionar(formulario.autor)

                self.carregar_autores()

                self.mostrar_sucesso("Autor cadastrado com sucesso!")

            except ValueError as erro:
                self.mostrar_aviso(str(erro))

            except Exception as erro:
                self.mostrar_aviso(f"Erro ao cadastrar autor:\n{erro}")

    # --------------------------------------------------
    # Edição
    # --------------------------------------------------

    def editar_autor(self):

        linha = self.tabela.currentRow()

        if linha < 0:
            self.mostrar_aviso("Selecione um autor para editar.")
            return

        autor_id = int(self.tabela.item(linha, 0).text())

        autores = self.repository.listar()

        autor = next((item for item in autores if item.id == autor_id), None)

        if not autor:
            return

        formulario = FormularioAutor(autor, self)

        if formulario.exec() == DialogoOverlay.Accepted:

            try:
                self.repository.atualizar(formulario.autor)

                self.carregar_autores()

                self.mostrar_sucesso("Autor atualizado com sucesso!")

            except ValueError as erro:
                self.mostrar_aviso(str(erro))

            except Exception as erro:
                self.mostrar_aviso(f"Erro ao atualizar autor:\n{erro}")

    # --------------------------------------------------
    # Exclusão
    # --------------------------------------------------

    def excluir_autor(self):

        linha = self.tabela.currentRow()

        if linha < 0:
            self.mostrar_aviso("Selecione um autor para excluir.")
            return

        autor_id = int(self.tabela.item(linha, 0).text())

        nome = self.tabela.item(linha, 1).text()

        # Confirmação de exclusão
        dialogo = DialogoOverlay(self)

        dialogo.setWindowTitle("Confirmar exclusão")
        dialogo.setDialogWidth(380)

        layout = dialogo.conteudo_layout

        mensagem = QLabel(f"Deseja realmente excluir o autor:\n\n{nome}?")

        mensagem.setWordWrap(True)
        mensagem.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(mensagem)

        botoes = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Yes | QDialogButtonBox.StandardButton.No
        )

        botoes.accepted.connect(dialogo.accept)
        botoes.rejected.connect(dialogo.reject)

        layout.addWidget(botoes)

        if dialogo.exec() == DialogoOverlay.Accepted:

            try:

                resultado = self.repository.excluir(autor_id)

                if resultado:
                    self.carregar_autores()
                    self.mostrar_sucesso("Autor excluído com sucesso!")

            except sqlite3.IntegrityError:

                self.mostrar_aviso(
                    "Este autor possui livros cadastrados.\n"
                    "Não é possível excluí-lo."
                )

    # --------------------------------------------------
    # Pesquisa
    # --------------------------------------------------

    def pesquisar_autores(self):

        self.pagina_atual = 0
        self.carregar_autores()

    def limpar_pesquisa(self):

        self.campo_pesquisa.clear()

        self.carregar_autores()

    # --------------------------------------------------
    # Mensagens
    # --------------------------------------------------

    def mostrar_sucesso(self, texto):

        dialogo = DialogoOverlay(self)

        dialogo.setWindowTitle("Operação concluída")
        dialogo.setDialogWidth(430)

        layout = dialogo.conteudo_layout

        linha = QHBoxLayout()

        icone = QLabel("✔")
        icone.setStyleSheet("""
            QLabel {
                color: #16a34a;
                font-size: 32px;
                font-weight: bold;
                min-width: 45px;
            }
        """)

        linha.addWidget(icone)

        mensagem = QLabel(texto)
        mensagem.setWordWrap(True)

        linha.addWidget(mensagem, 1)

        layout.addLayout(linha)

        botoes = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok)

        botoes.accepted.connect(dialogo.accept)

        layout.addWidget(botoes)

        dialogo.exec()

    def mostrar_aviso(self, texto):

        dialogo = DialogoOverlay(self)

        dialogo.setWindowTitle("Atenção")
        dialogo.setDialogWidth(430)

        layout = dialogo.conteudo_layout

        linha = QHBoxLayout()

        icone = QLabel("⚠")
        icone.setStyleSheet("""
            QLabel {
                color: #D97706;
                font-size: 32px;
                font-weight: bold;
                min-width: 45px;
            }
        """)

        linha.addWidget(icone)

        mensagem = QLabel(texto)
        mensagem.setWordWrap(True)

        linha.addWidget(mensagem, 1)

        layout.addLayout(linha)

        botoes = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok)

        botoes.accepted.connect(dialogo.accept)

        layout.addWidget(botoes)

        dialogo.exec()

    # Atualizar controles de paginação
    def atualizar_controles_paginacao(self):

        self.label_pagina.setText(
            f"Página {self.pagina_atual + 1} de {self.total_paginas}"
            f"  |  {self.total_autores} autores"
        )

        self.btn_primeira.setEnabled(self.pagina_atual > 0)
        self.btn_anterior.setEnabled(self.pagina_atual > 0)

        self.btn_proxima.setEnabled(self.pagina_atual < self.total_paginas - 1)

        self.btn_ultima.setEnabled(self.pagina_atual < self.total_paginas - 1)

    def ir_primeira_pagina(self):

        self.pagina_atual = 0
        self.carregar_autores()

    def ir_pagina_anterior(self):

        if self.pagina_atual > 0:
            self.pagina_atual -= 1
            self.carregar_autores()

    def ir_proxima_pagina(self):

        if self.pagina_atual < self.total_paginas - 1:
            self.pagina_atual += 1
            self.carregar_autores()

    def ir_ultima_pagina(self):

        self.pagina_atual = self.total_paginas - 1
        self.carregar_autores()

    def alterar_quantidade_por_pagina(self):

        self.itens_por_pagina = self.combo_limite.currentData()
        self.pagina_atual = 0
        self.carregar_autores()
