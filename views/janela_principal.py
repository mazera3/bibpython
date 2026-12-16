import sys

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QStackedWidget,
    QButtonGroup,
)

from views.livros_view import LivrosView
from views.leitores_view import LeitoresView
from views.emprestimos_view import EmprestimosView
from views.inicio_view import InicioView
from views.janela_relatorios import JanelaRelatorios
from views.sistema_view import SistemaView


class JanelaPrincipal(QMainWindow):

    def __init__(self):

        super().__init__()

        self.setWindowTitle("Sistema de Biblioteca")
        self.resize(1100, 700)

        # Widget central
        central = QWidget()
        self.setCentralWidget(central)

        layout_principal = QHBoxLayout(central)
        layout_principal.setContentsMargins(0, 0, 0, 0)
        layout_principal.setSpacing(0)

        # --------------------------------------------------
        # MENU LATERAL
        # --------------------------------------------------

        menu = QWidget()
        menu.setObjectName("menuLateral")
        menu.setFixedWidth(200)

        layout_menu = QVBoxLayout(menu)
        layout_menu.setContentsMargins(12, 20, 12, 20)
        layout_menu.setSpacing(10)

        titulo_menu = QLabel("BIBLIOTECA")
        titulo_menu.setObjectName("tituloMenu")
        titulo_menu.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout_menu.addWidget(titulo_menu)
        layout_menu.addSpacing(20)

        # Grupo exclusivo de botões
        self.grupo_menu = QButtonGroup(self)
        self.grupo_menu.setExclusive(True)

        self.botoes_menu = []

        opcoes = [
            "Início",
            "Empréstimos",
            "Livros",
            "Leitores",
            "Relatórios",
            "Sistema",
        ]

        for indice, texto in enumerate(opcoes):

            botao = QPushButton(texto)
            botao.setObjectName("btnMenu")
            botao.setCheckable(True)
            botao.setCursor(Qt.CursorShape.PointingHandCursor)

            botao.clicked.connect(
                lambda checked=False, i=indice: self.mostrar_pagina(i)
            )

            self.grupo_menu.addButton(botao)
            self.botoes_menu.append(botao)

            layout_menu.addWidget(botao)

        layout_menu.addStretch()

        layout_principal.addWidget(menu)

        # --------------------------------------------------
        # ÁREA DE CONTEÚDO
        # --------------------------------------------------

        area_conteudo = QWidget()

        layout_conteudo = QVBoxLayout(area_conteudo)
        layout_conteudo.setContentsMargins(15, 15, 15, 10)
        layout_conteudo.setSpacing(10)

        # Páginas
        self.paginas = QStackedWidget()

        # Início
        self.inicio_view = InicioView()

        # Empréstimos
        self.emprestimos_view = EmprestimosView()

        # Livros
        self.livros_view = LivrosView()

        # Leitores
        self.leitores_view = LeitoresView()

        # Relatórios
        self.relatorios_view = JanelaRelatorios()

        # Sistema
        self.sistema_view = SistemaView()

        # Adicionar páginas ao QStackedWidget
        self.paginas.addWidget(self.inicio_view)
        self.paginas.addWidget(self.emprestimos_view)
        self.paginas.addWidget(self.livros_view)
        self.paginas.addWidget(self.leitores_view)
        self.paginas.addWidget(self.relatorios_view)
        self.paginas.addWidget(self.sistema_view)

        layout_conteudo.addWidget(self.paginas, stretch=1)

        layout_principal.addWidget(area_conteudo, stretch=1)

        # Abrir inicialmente a página Início
        self.mostrar_pagina(0)

    # --------------------------------------------------
    # CRIAÇÃO DE PÁGINAS SIMPLES
    # --------------------------------------------------

    def criar_pagina(self, titulo, descricao):

        pagina = QWidget()

        layout = QVBoxLayout(pagina)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        label_titulo = QLabel(titulo)
        label_titulo.setAlignment(Qt.AlignmentFlag.AlignCenter)

        label_titulo.setStyleSheet("""
            font-size: 24px;
            font-weight: bold;
            padding: 10px;
        """)

        label_descricao = QLabel(descricao)
        label_descricao.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(label_titulo)
        layout.addWidget(label_descricao)

        return pagina

    # --------------------------------------------------
    # NAVEGAÇÃO
    # --------------------------------------------------

    def mostrar_pagina(self, indice):

        self.paginas.setCurrentIndex(indice)

        self.botoes_menu[indice].setChecked(True)

        # Atualizar dados ao entrar nas telas
        if indice == 0:  # Início
            self.inicio_view.atualizar_estatisticas()

        elif indice == 1:  # Empréstimos
            self.emprestimos_view.carregar_emprestimos()

        elif indice == 2:  # Livros
            self.livros_view.carregar_livros()

        elif indice == 3:  # Leitores
            self.leitores_view.carregar_leitores()
