# views/janela_principal.py
import sys
from utils.recursos import caminho_recurso
from PySide6.QtGui import QPixmap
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
    QToolButton,
    QMessageBox,
)

from views.livros_view import LivrosView
from views.leitores_view import LeitoresView
from views.emprestimos_view import EmprestimosView
from views.inicio_view import InicioView
from views.janela_relatorios import JanelaRelatorios
from views.sistema_view import SistemaView
from views.autores_view import AutoresView
from views.editoras_view import EditorasView
from views.exemplares_view import ExemplaresView
from views.generos_view import GenerosView
from views.tipos_view import TiposView
from utils.dialogo_overlay import DialogoOverlay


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

        titulo_menu = QLabel("📖 EEB. F. Mazzola")
        titulo_menu.setObjectName("tituloMenu")
        titulo_menu.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout_menu.addWidget(titulo_menu)

        # Logo da biblioteca
        logo = QLabel()
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)

        pixmap = QPixmap("assets/logo.jpg")
        pixmap = QPixmap(str(caminho_recurso("assets/logo.jpg")))

        logo.setPixmap(
            pixmap.scaled(
                120,
                120,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
        )

        layout_menu.addWidget(logo)

        layout_menu.addWidget(titulo_menu)
        layout_menu.addSpacing(20)

        # Grupo exclusivo de botões
        self.grupo_menu = QButtonGroup(self)
        self.grupo_menu.setExclusive(True)

        self.botoes_menu = []

        # Botão Início
        self.adicionar_botao_menu(layout_menu, "🏠  INÍCIO", 0)

        # Botão Empréstimos
        self.adicionar_botao_menu(layout_menu, "💰  EMPRÉSTIMOS", 1)

        # Submenu Cadastros
        self.btn_cadastros = QPushButton("📑  CADASTROS  ▼")
        self.btn_cadastros.setObjectName("btnMenu")
        self.btn_cadastros.setCursor(Qt.CursorShape.PointingHandCursor)

        layout_menu.addWidget(self.btn_cadastros)

        # Área dos itens do submenu
        self.submenu_cadastros = QWidget()

        layout_submenu = QVBoxLayout(self.submenu_cadastros)
        layout_submenu.setContentsMargins(15, 0, 0, 0)
        layout_submenu.setSpacing(5)

        self.adicionar_botao_menu(layout_submenu, "📚  Livros", 2)
        self.adicionar_botao_menu(layout_submenu, "👤  Autores", 3)
        self.adicionar_botao_menu(layout_submenu, "📝  Editoras", 4)
        self.adicionar_botao_menu(layout_submenu, "👥  Leitores", 5)
        self.adicionar_botao_menu(layout_submenu, "🏷️  Gêneros", 6)
        self.adicionar_botao_menu(layout_submenu, "📋  Tipos", 7)
        self.adicionar_botao_menu(layout_submenu, "📦  Exemplares", 8)

        layout_menu.addWidget(self.submenu_cadastros)

        self.submenu_cadastros.setVisible(False)

        self.btn_cadastros.clicked.connect(self.alternar_submenu_cadastros)

        # Demais opções
        self.adicionar_botao_menu(layout_menu, "📊  RELATÓRIOS", 9)
        self.adicionar_botao_menu(layout_menu, "⚒️  SISTEMA", 10)

        # Botão Sair
        self.btn_sair = QPushButton("🚪  SAIR")
        self.btn_sair.setObjectName("btnMenu")
        self.btn_sair.setMinimumHeight(40)
        self.btn_sair.setVisible(True)

        self.btn_sair.clicked.connect(self.confirmar_saida)

        layout_menu.addWidget(self.btn_sair)

        layout_menu.addStretch()

        # **************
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

        # Exemplares
        self.exemplares_view = ExemplaresView()

        # Autores
        self.autores_view = AutoresView()

        # Editoras
        self.editoras_view = EditorasView()

        # Leitores
        self.leitores_view = LeitoresView()

        # Gêneros
        self.generos_view = GenerosView()

        # Tipos
        self.tipos_view = TiposView()

        # Relatórios
        self.relatorios_view = JanelaRelatorios()

        # Sistema
        self.sistema_view = SistemaView()

        # Adicionar páginas ao QStackedWidget
        self.paginas.addWidget(self.inicio_view)
        self.paginas.addWidget(self.emprestimos_view)
        self.paginas.addWidget(self.livros_view)
        self.paginas.addWidget(self.autores_view)
        self.paginas.addWidget(self.editoras_view)
        self.paginas.addWidget(self.leitores_view)
        self.paginas.addWidget(self.generos_view)
        self.paginas.addWidget(self.tipos_view)
        self.paginas.addWidget(self.exemplares_view)
        self.paginas.addWidget(self.relatorios_view)
        self.paginas.addWidget(self.sistema_view)
        # sinal de retorno
        self.exemplares_view.voltar_solicitado.connect(lambda: self.mostrar_pagina(2))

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

        elif indice == 3:  # Autores
            self.autores_view.carregar_autores()

        elif indice == 4:  # Editoras
            self.editoras_view.carregar_editoras()

        elif indice == 5:  # Leitores
            self.leitores_view.carregar_leitores()

        elif indice == 6:
            self.generos_view.carregar_generos()

        elif indice == 7:
            self.tipos_view.carregar_tipos()

        elif indice == 8:  # Exemplares

            self.exemplares_view.livro = None

            self.exemplares_view.label_livro.setText("Todos os exemplares cadastrados")

            self.exemplares_view.carregar_exemplares()

        # Manter o submenu aberto quando uma tela de cadastro estiver ativa
        if indice in (2, 3, 4, 5, 6, 7, 8):

            self.submenu_cadastros.setVisible(True)
            self.btn_cadastros.setText("📑  CADASTROS  ▼")

    def adicionar_botao_menu(self, layout, texto, indice):

        botao = QPushButton(texto)
        botao.setObjectName("btnMenu")
        botao.setCheckable(True)
        botao.setCursor(Qt.CursorShape.PointingHandCursor)

        botao.clicked.connect(lambda checked=False, i=indice: self.mostrar_pagina(i))

        self.grupo_menu.addButton(botao)
        self.botoes_menu.append(botao)

        layout.addWidget(botao)

    def alternar_submenu_cadastros(self):

        visivel = not self.submenu_cadastros.isVisible()

        self.submenu_cadastros.setVisible(visivel)

        self.btn_cadastros.setText(
            "📑  CADASTROS  ▼" if visivel else "📑  CADASTROS  ▶"
        )

    # mostra exemplares
    def mostrar_exemplares(self, livro):

        self.exemplares_view.carregar_livro(livro)

        self.paginas.setCurrentWidget(self.exemplares_view)

        # Mantém Livros selecionado no menu lateral
        self.botoes_menu[2].setChecked(True)

    # --------------------------------------------------
    # ENCERRAMENTO DO SISTEMA
    # --------------------------------------------------

    def confirmar_saida(self):

        dialogo = DialogoOverlay(self)
        dialogo.setWindowTitle("Encerrar Sistema")
        dialogo.setDialogWidth(380)

        mensagem = QLabel("Deseja realmente sair da Biblioteca?")
        mensagem.setAlignment(Qt.AlignmentFlag.AlignCenter)
        mensagem.setWordWrap(True)

        dialogo.conteudo_layout.addWidget(mensagem)

        botoes = QHBoxLayout()

        btn_cancelar = QPushButton("Cancelar")
        btn_cancelar.setObjectName("btnCancelar")
        btn_cancelar.clicked.connect(dialogo.reject)

        btn_sair = QPushButton("Sair")
        btn_sair.setObjectName("btnExcluir")
        btn_sair.clicked.connect(dialogo.accept)

        botoes.addWidget(btn_cancelar)
        botoes.addWidget(btn_sair)

        dialogo.conteudo_layout.addLayout(botoes)

        if dialogo.exec() == DialogoOverlay.Accepted:
            self.close()
