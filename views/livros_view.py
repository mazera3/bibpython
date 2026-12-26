import sqlite3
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
    QComboBox,
)

from repositories.livro_repository import LivroRepository
from views.formulario_livro import FormularioLivro
from utils.dialogo_overlay import DialogoOverlay


class LivrosView(QWidget):

    def __init__(self, parent=None):

        super().__init__(parent)

        self.repository = LivroRepository()

        # Controle da paginação
        self.pagina_atual = 0
        self.itens_por_pagina = 20
        self.total_livros = 0
        self.total_paginas = 1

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
        btn_editar.setObjectName("btnEditar")
        btn_editar.clicked.connect(self.editar_livro)

        # Botão Gerenciar exemplares
        btn_exemplares = QPushButton("Gerenciar exemplares")
        btn_exemplares.setObjectName("btnExemplares")
        btn_exemplares.clicked.connect(self.gerenciar_exemplares)

        # Botão Excluir
        btn_excluir = QPushButton("Excluir")
        btn_excluir.setObjectName("btnExcluir")
        btn_excluir.clicked.connect(self.excluir_livro)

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

        # Adicionando os botões
        barra_ferramentas.addWidget(btn_novo)
        barra_ferramentas.addWidget(btn_editar)
        barra_ferramentas.addWidget(btn_exemplares)
        barra_ferramentas.addWidget(btn_excluir)
        barra_ferramentas.addLayout(layout_pesquisa)
        barra_ferramentas.addWidget(btn_atualizar)

        layout.addLayout(barra_ferramentas)

        # Tabela de livros
        self.tabela = QTableWidget()

        self.tabela.setAlternatingRowColors(True)

        self.tabela.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)

        self.tabela.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)

        self.tabela.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)

        self.tabela.verticalHeader().setVisible(False)

        self.tabela.setColumnCount(9)

        self.tabela.setHorizontalHeaderLabels(
            [
                "ID",
                "Título",
                "Autor",
                "Editora",
                "Gênero",
                "Tipo",
                "ISBN",
                "Ano",
                "Código",
            ]
        )

        cabecalho = self.tabela.horizontalHeader()

        # Ajusta automaticamente conforme o conteúdo
        cabecalho.setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)

        # A coluna Título ocupa o espaço restante
        cabecalho.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)

        layout.addWidget(self.tabela, stretch=1)

        # --------------------------------------------------
        # Paginação
        # --------------------------------------------------

        barra_paginacao = QHBoxLayout()

        # Primeira página
        self.btn_primeira = QPushButton("<<")
        self.btn_primeira.setToolTip("Primeira página")
        self.btn_primeira.clicked.connect(self.ir_primeira_pagina)

        # Página anterior
        self.btn_anterior = QPushButton("<")
        self.btn_anterior.setToolTip("Página anterior")
        self.btn_anterior.clicked.connect(self.ir_pagina_anterior)

        # Indicador
        self.label_pagina = QLabel("Página 1 de 1")
        self.label_pagina.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Próxima página
        self.btn_proxima = QPushButton(">")
        self.btn_proxima.setToolTip("Próxima página")
        self.btn_proxima.clicked.connect(self.ir_proxima_pagina)

        # Última página
        self.btn_ultima = QPushButton(">>")
        self.btn_ultima.setToolTip("Última página")
        self.btn_ultima.clicked.connect(self.ir_ultima_pagina)

        # Quantidade por página
        self.combo_limite = QComboBox()
        self.combo_limite.addItem("20 por página", 20)
        self.combo_limite.addItem("25 por página", 25)
        self.combo_limite.addItem("50 por página", 50)
        self.combo_limite.addItem("75 por página", 75)
        self.combo_limite.addItem("100 por página", 100)

        self.combo_limite.setCurrentIndex(0)

        self.combo_limite.currentIndexChanged.connect(
            self.alterar_quantidade_por_pagina
        )

        barra_paginacao.addWidget(self.btn_primeira)
        barra_paginacao.addWidget(self.btn_anterior)
        barra_paginacao.addWidget(self.label_pagina)
        barra_paginacao.addWidget(self.btn_proxima)
        barra_paginacao.addWidget(self.btn_ultima)

        barra_paginacao.addStretch()

        barra_paginacao.addWidget(QLabel("Exibir:"))
        barra_paginacao.addWidget(self.combo_limite)

        layout.addLayout(barra_paginacao)

        # Carregar livros
        self.carregar_livros()

    # --------------------------------------------------
    # Listagem
    # --------------------------------------------------

    def carregar_livros(self):

        termo = self.campo_pesquisa.text().strip()

        # Conta os registros
        if termo:
            self.total_livros = self.repository.contar_busca(termo)
        else:
            self.total_livros = self.repository.contar_todos()

        # Calcula o total de páginas
        self.total_paginas = max(
            1, (self.total_livros + self.itens_por_pagina - 1) // self.itens_por_pagina
        )

        # Garante que a página atual seja válida
        if self.pagina_atual >= self.total_paginas:
            self.pagina_atual = self.total_paginas - 1

        deslocamento = self.pagina_atual * self.itens_por_pagina

        # Carrega somente os registros da página
        if termo:
            livros = self.repository.buscar_paginado(
                termo, self.itens_por_pagina, deslocamento
            )
        else:
            livros = self.repository.listar_paginado(
                self.itens_por_pagina, deslocamento
            )

        self.exibir_livros(livros)

        self.atualizar_controles_paginacao()

    # --------------------------------------------------
    # Navegação da paginação
    # --------------------------------------------------

    def atualizar_controles_paginacao(self):

        self.label_pagina.setText(
            f"Página {self.pagina_atual + 1} de {self.total_paginas}"
            f"  |  {self.total_livros} livros"
        )

        self.btn_primeira.setEnabled(self.pagina_atual > 0)
        self.btn_anterior.setEnabled(self.pagina_atual > 0)

        self.btn_proxima.setEnabled(self.pagina_atual < self.total_paginas - 1)

        self.btn_ultima.setEnabled(self.pagina_atual < self.total_paginas - 1)

    def ir_primeira_pagina(self):

        self.pagina_atual = 0
        self.carregar_livros()

    def ir_pagina_anterior(self):

        if self.pagina_atual > 0:
            self.pagina_atual -= 1
            self.carregar_livros()

    def ir_proxima_pagina(self):

        if self.pagina_atual < self.total_paginas - 1:
            self.pagina_atual += 1
            self.carregar_livros()

    def ir_ultima_pagina(self):

        self.pagina_atual = self.total_paginas - 1
        self.carregar_livros()

    def alterar_quantidade_por_pagina(self):

        self.itens_por_pagina = self.combo_limite.currentData()

        self.pagina_atual = 0

        self.carregar_livros()

    def exibir_livros(self, livros):

        self.tabela.setRowCount(len(livros))

        for linha, livro in enumerate(livros):

            self.tabela.setItem(linha, 0, QTableWidgetItem(str(livro.id)))

            self.tabela.setItem(linha, 1, QTableWidgetItem(livro.titulo))

            self.tabela.setItem(linha, 2, QTableWidgetItem(livro.autor_nome or ""))

            self.tabela.setItem(linha, 3, QTableWidgetItem(livro.editora_nome or ""))

            self.tabela.setItem(linha, 4, QTableWidgetItem(livro.genero_nome or ""))

            self.tabela.setItem(linha, 5, QTableWidgetItem(livro.tipo_nome or ""))

            self.tabela.setItem(linha, 6, QTableWidgetItem(livro.isbn or ""))

            self.tabela.setItem(linha, 7, QTableWidgetItem(livro.ano or ""))

            self.tabela.setItem(linha, 8, QTableWidgetItem(livro.codigo or ""))

        self.tabela.clearSelection()
        self.tabela.setCurrentCell(-1, -1)

    # --------------------------------------------------
    # Cadastro
    # --------------------------------------------------

    def novo_livro(self):

        formulario = FormularioLivro(parent=self)

        if formulario.exec() == DialogoOverlay.Accepted:

            try:

                livro = formulario.livro

                self.repository.adicionar(livro)

                self.carregar_livros()

                self.mostrar_sucesso("Livro cadastrado com sucesso!")

            except ValueError as erro:

                self.mostrar_aviso(str(erro))

            except Exception as erro:

                self.mostrar_aviso(f"Não foi possível cadastrar o livro.\n\n{erro}")

    # --------------------------------------------------
    # Edição
    # --------------------------------------------------

    def editar_livro(self):

        linha = self.tabela.currentRow()

        if linha < 0:
            self.mostrar_aviso("Selecione um livro para editar.")
            return

        livro_id = int(self.tabela.item(linha, 0).text())

        livro = self.repository.buscar_por_id(livro_id)

        if not livro:
            return

        formulario = FormularioLivro(livro, self)

        if formulario.exec() == DialogoOverlay.Accepted:

            try:

                self.repository.atualizar(formulario.livro)

                self.carregar_livros()

                self.mostrar_sucesso("Livro atualizado com sucesso!")

            except ValueError as erro:

                self.mostrar_aviso(str(erro))

            except Exception as erro:

                self.mostrar_aviso(f"Não foi possível atualizar o livro.\n\n{erro}")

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

        # Confirmação de exclusão
        dialogo = DialogoOverlay(self)

        dialogo.setWindowTitle("Confirmar exclusão")
        dialogo.setDialogWidth(380)

        mensagem = QLabel(f"Deseja realmente excluir o livro:\n\n{titulo}?")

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

            try:

                resultado = self.repository.excluir(livro_id)

                if resultado:

                    self.carregar_livros()

                    self.mostrar_sucesso("Livro excluído com sucesso!")

                else:

                    self.mostrar_aviso("Não foi possível excluir o livro.")

            except sqlite3.IntegrityError:

                self.mostrar_aviso(
                    "Este livro não pode ser excluído! Ele possui exemplares com empréstimos"
                )

    # --------------------------------------------------
    # Pesquisa
    # --------------------------------------------------

    def pesquisar_livros(self):

        self.pagina_atual = 0

        self.carregar_livros()

    def limpar_pesquisa(self):

        self.campo_pesquisa.clear()

        self.pagina_atual = 0

        self.carregar_livros()

    # --------------------------------------------------
    # Mensagens
    # --------------------------------------------------

    def mostrar_sucesso(self, texto):

        dialogo = DialogoOverlay(self)
        dialogo.setWindowTitle("Sucesso")
        dialogo.setDialogWidth(350)

        layout = QHBoxLayout()

        icone = QLabel("✔")
        icone.setStyleSheet("""
            color: #16a34a;
            font-size: 24px;
            font-weight: bold;
        """)

        mensagem = QLabel(texto)
        mensagem.setWordWrap(True)

        layout.addWidget(icone)
        layout.addWidget(mensagem)

        dialogo.conteudo_layout.addLayout(layout)

        botoes = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok)

        botoes.accepted.connect(dialogo.accept)

        dialogo.conteudo_layout.addWidget(botoes)

        dialogo.exec()

    def mostrar_aviso(self, texto):

        dialogo = DialogoOverlay(self)
        dialogo.setWindowTitle("Atenção")
        dialogo.setDialogWidth(350)

        layout = QHBoxLayout()

        icone = QLabel("⚠")
        icone.setStyleSheet("""
            color: #d97706;
            font-size: 24px;
            font-weight: bold;
        """)

        mensagem = QLabel(texto)
        mensagem.setWordWrap(True)

        layout.addWidget(icone)
        layout.addWidget(mensagem)

        dialogo.conteudo_layout.addLayout(layout)

        botoes = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok)

        botoes.accepted.connect(dialogo.accept)

        dialogo.conteudo_layout.addWidget(botoes)

        dialogo.exec()

    # --------------------------------------------------
    # GERENCIAMENTO DE EXEMPLARES
    # --------------------------------------------------

    def gerenciar_exemplares(self):

        linha = self.tabela.currentRow()

        if linha < 0:
            self.mostrar_aviso("Selecione um livro para gerenciar seus exemplares.")
            return

        livro_id = int(self.tabela.item(linha, 0).text())

        livro = self.repository.buscar_por_id(livro_id)

        if not livro:
            self.mostrar_aviso("Não foi possível localizar o livro.")
            return

        janela_principal = self.window()

        janela_principal.mostrar_exemplares(livro)
