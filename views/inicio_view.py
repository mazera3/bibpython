# views/inicio_view.py
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QGridLayout,
    QLabel,
    QFrame,
)

from repositories.livro_repository import LivroRepository
from repositories.leitor_repository import LeitorRepository
from repositories.exemplar_repository import ExemplarRepository
from repositories.autor_repository import AutorRepository
from repositories.editora_repository import EditoraRepository
from repositories.emprestimo_repository import EmprestimoRepository
from repositories.genero_repository import GeneroRepository
from repositories.tipo_repository import TipoRepository


class InicioView(QWidget):

    def __init__(self, parent=None):

        super().__init__(parent)

        # Repositórios
        self.livro_repository = LivroRepository()
        self.leitor_repository = LeitorRepository()
        self.exemplar_repository = ExemplarRepository()
        self.autor_repository = AutorRepository()
        self.editora_repository = EditoraRepository()
        self.emprestimo_repository = EmprestimoRepository()
        self.genero_repository = GeneroRepository()
        self.tipo_repository = TipoRepository()

        self.cards = {}

        # Layout principal
        layout = QVBoxLayout(self)
        layout.setSpacing(25)
        layout.setContentsMargins(20, 20, 20, 20)

        # Título principal
        titulo = QLabel("Painel Geral da Biblioteca EEB F. Mazzola")

        titulo.setStyleSheet("""
            font-size: 24px;
            font-weight: bold;
            color: #1E293B;
            padding: 5px;
        """)

        layout.addWidget(titulo)

        # --------------------------------------------------
        # ESTATÍSTICAS
        # --------------------------------------------------

        layout.addWidget(self.criar_titulo_secao("Estatísticas da Biblioteca"))

        grade = QGridLayout()
        grade.setSpacing(15)

        for coluna in range(4):
            grade.setColumnStretch(coluna, 1)

        self.criar_cartao(grade, 0, 0, "Total de Livros", "total_livros", "#2563EB")
        self.criar_cartao(
            grade, 0, 1, "Total de Exemplares", "total_exemplares", "#0891B2"
        )
        self.criar_cartao(grade, 0, 2, "Total de Autores", "total_autores", "#7C3AED")
        self.criar_cartao(grade, 0, 3, "Total de Editoras", "total_editoras", "#D97706")

        self.criar_cartao(grade, 1, 0, "Total de Leitores", "total_leitores", "#16A34A")
        self.criar_cartao(
            grade, 1, 1, "Empréstimos Disponiveis", "emprestimos_ativos", "#DC2626"
        )
        self.criar_cartao(grade, 1, 2, "Total de Gêneros", "total_generos", "#9333EA")
        self.criar_cartao(grade, 1, 3, "Total de Tipos", "total_tipos", "#0F766E")

        layout.addLayout(grade)

        # --------------------------------------------------
        # SOBRE O SISTEMA
        # --------------------------------------------------

        layout.addWidget(self.criar_titulo_secao("Sobre o Sistema"))

        painel = QFrame()

        painel.setStyleSheet("""
            QFrame {
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 10px;
            }
        """)

        painel_layout = QVBoxLayout(painel)
        painel_layout.setContentsMargins(25, 20, 25, 20)
        painel_layout.setSpacing(12)

        descricao_titulo = QLabel("Sistema de Gerenciamento de Biblioteca")

        descricao_titulo.setStyleSheet("""
            font-size: 18px;
            font-weight: bold;
            color: #1E293B;
            border: none;
        """)

        descricao = QLabel(
            "Uma solução desenvolvida em Python para facilitar "
            "a organização e o gerenciamento de bibliotecas.\n\n"
            "O sistema permite cadastrar e administrar livros, "
            "exemplares, autores, editoras e leitores, além de "
            "controlar empréstimos e devoluções.\n\n"
            "Também oferece recursos de pesquisa, relatórios, "
            "importação de dados e ferramentas de backup e restauração, "
            "proporcionando mais organização, segurança e eficiência "
            "na administração do acervo.\n\n"
            "Duvidas: mazera3@gmail.com"
        )

        descricao.setWordWrap(True)

        descricao.setStyleSheet("""
            font-size: 14px;
            color: #475569;
            line-height: 1.5;
            border: none;
        """)

        painel_layout.addWidget(descricao_titulo)
        painel_layout.addWidget(descricao)

        layout.addWidget(painel)

        # Espaço restante
        layout.addStretch()

        # Carregar estatísticas
        self.atualizar_estatisticas()

    # --------------------------------------------------
    # TÍTULO DAS SEÇÕES
    # --------------------------------------------------

    def criar_titulo_secao(self, texto):

        titulo = QLabel(texto)

        titulo.setStyleSheet("""
            font-size: 17px;
            font-weight: bold;
            color: #334155;
            padding: 5px;
        """)

        return titulo

    # --------------------------------------------------
    # CRIAÇÃO DOS CARTÕES
    # --------------------------------------------------

    def criar_cartao(self, grade, linha, coluna, titulo, chave, cor):

        cartao = QFrame()

        cartao.setMinimumHeight(115)

        cartao.setStyleSheet(f"""
            QFrame {{
                background-color: {cor};
                border-radius: 10px;
            }}
        """)

        conteudo = QVBoxLayout(cartao)
        conteudo.setContentsMargins(12, 12, 12, 12)
        conteudo.setSpacing(8)

        texto_titulo = QLabel(titulo)

        texto_titulo.setAlignment(Qt.AlignmentFlag.AlignCenter)

        texto_titulo.setStyleSheet("""
            color: white;
            font-size: 14px;
            font-weight: bold;
            border: none;
        """)

        valor = QLabel("0")

        valor.setAlignment(Qt.AlignmentFlag.AlignCenter)

        valor.setStyleSheet("""
            color: white;
            font-size: 30px;
            font-weight: bold;
            border: none;
        """)

        conteudo.addWidget(texto_titulo)
        conteudo.addWidget(valor)

        grade.addWidget(cartao, linha, coluna)

        self.cards[chave] = valor

    # --------------------------------------------------
    # ATUALIZAÇÃO DAS ESTATÍSTICAS
    # --------------------------------------------------

    def atualizar_estatisticas(self):

        self.cards["total_livros"].setText(str(self.livro_repository.contar_todos()))

        self.cards["total_exemplares"].setText(
            str(self.exemplar_repository.contar_todos())
        )

        self.cards["total_autores"].setText(str(self.autor_repository.contar_todos()))

        self.cards["total_editoras"].setText(
            str(self.editora_repository.contar_todas())
        )

        self.cards["total_leitores"].setText(str(len(self.leitor_repository.listar())))

        self.cards["emprestimos_ativos"].setText(
            str(self.emprestimo_repository.contar_ativos())
        )

        self.cards["total_generos"].setText(str(self.genero_repository.contar_todos()))

        self.cards["total_tipos"].setText(str(self.tipo_repository.contar_todos()))
