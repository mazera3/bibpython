from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QLabel,
    QFrame,
)

from repositories.livro_repository import LivroRepository
from repositories.leitor_repository import LeitorRepository
from repositories.emprestimo_repository import EmprestimoRepository


class InicioView(QWidget):

    def __init__(self, parent=None):

        super().__init__(parent)

        self.livro_repository = LivroRepository()
        self.leitor_repository = LeitorRepository()
        self.emprestimo_repository = EmprestimoRepository()

        self.cards = {}

        # Layout principal
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        layout.setSpacing(20)

        # Título
        titulo = QLabel("Painel Geral da Biblioteca")

        titulo.setStyleSheet("""
            font-size: 24px;
            font-weight: bold;
            padding: 15px;
        """)

        layout.addWidget(titulo)

        # --------------------------------------------------
        # EMPRÉSTIMOS
        # --------------------------------------------------

        layout.addWidget(self.criar_titulo_secao("Empréstimos"))

        grade_emprestimos = QGridLayout()
        grade_emprestimos.setSpacing(15)

        self.criar_cartao(
            grade_emprestimos, 0, 0, "Total registrados", "total_emprestimos", "#2563EB"
        )

        self.criar_cartao(
            grade_emprestimos,
            0,
            1,
            "Empréstimos ativos",
            "emprestimos_ativos",
            "#0891B2",
        )

        self.criar_cartao(
            grade_emprestimos,
            0,
            2,
            "Empréstimos atrasados",
            "emprestimos_atrasados",
            "#DC2626",
        )

        self.criar_cartao(
            grade_emprestimos, 0, 3, "Devoluções realizadas", "devolucoes", "#16A34A"
        )

        layout.addLayout(grade_emprestimos)

        layout.addStretch()

        # --------------------------------------------------
        # ACERVO
        # --------------------------------------------------

        layout.addWidget(self.criar_titulo_secao("Acervo de Livros"))

        grade_livros = QGridLayout()
        grade_livros.setSpacing(15)

        self.criar_cartao(
            grade_livros, 0, 0, "Total de livros", "total_livros", "#2563EB"
        )

        self.criar_cartao(
            grade_livros, 0, 1, "Disponíveis", "livros_disponiveis", "#16A34A"
        )

        self.criar_cartao(
            grade_livros, 0, 2, "Emprestados", "livros_emprestados", "#EA580C"
        )

        self.criar_cartao(
            grade_livros,
            0,
            3,
            "Percentual emprestado",
            "percentual_emprestado",
            "#7C3AED",
        )

        layout.addLayout(grade_livros)

        # --------------------------------------------------
        # LEITORES
        # --------------------------------------------------

        layout.addWidget(self.criar_titulo_secao("Leitores"))

        grade_leitores = QGridLayout()
        grade_leitores.setSpacing(15)

        # Mantém a mesma distribuição de colunas dos outros cards
        for coluna in range(4):
            grade_leitores.setColumnStretch(coluna, 1)

        self.criar_cartao(
            grade_leitores, 0, 0, "Leitores cadastrados", "total_leitores", "#0891B2"
        )

        layout.addLayout(grade_leitores)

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
            padding: 5px 10px;
        """)

        return titulo

    # --------------------------------------------------
    # CRIAÇÃO DOS CARDS
    # --------------------------------------------------

    def criar_cartao(self, grade, linha, coluna, titulo, chave, cor):

        cartao = QFrame()

        cartao.setMinimumHeight(110)

        cartao.setStyleSheet(f"""
            QFrame {{
                background-color: {cor};
                border-radius: 10px;
            }}
        """)

        conteudo = QVBoxLayout(cartao)
        conteudo.setContentsMargins(12, 12, 12, 12)

        texto_titulo = QLabel(titulo)

        texto_titulo.setStyleSheet("""
            color: white;
            font-size: 13px;
            font-weight: bold;
        """)

        texto_titulo.setAlignment(Qt.AlignmentFlag.AlignCenter)

        valor = QLabel("0")

        valor.setStyleSheet("""
            color: white;
            font-size: 28px;
            font-weight: bold;
        """)

        valor.setAlignment(Qt.AlignmentFlag.AlignCenter)

        conteudo.addWidget(texto_titulo)
        conteudo.addWidget(valor)

        grade.addWidget(cartao, linha, coluna)

        self.cards[chave] = valor

    # --------------------------------------------------
    # ATUALIZAÇÃO DAS ESTATÍSTICAS
    # --------------------------------------------------

    def atualizar_estatisticas(self):

        # Livros
        estatisticas_livros = self.livro_repository.obter_estatisticas()

        self.cards["total_livros"].setText(str(estatisticas_livros["total"]))

        self.cards["livros_disponiveis"].setText(
            str(estatisticas_livros["disponiveis"])
        )

        self.cards["livros_emprestados"].setText(
            str(estatisticas_livros["emprestados"])
        )

        self.cards["percentual_emprestado"].setText(
            f'{estatisticas_livros["percentual_emprestados"]}%'
        )

        # Leitores
        leitores = self.leitor_repository.listar()

        self.cards["total_leitores"].setText(str(len(leitores)))

        # Empréstimos
        emprestimos = self.emprestimo_repository.listar()

        ativos = self.emprestimo_repository.listar_ativos()

        atrasados = self.emprestimo_repository.listar_atrasados()

        total_emprestimos = len(emprestimos)
        total_ativos = len(ativos)

        devolvidos = total_emprestimos - total_ativos

        self.cards["total_emprestimos"].setText(str(total_emprestimos))

        self.cards["emprestimos_ativos"].setText(str(total_ativos))

        self.cards["emprestimos_atrasados"].setText(str(len(atrasados)))

        self.cards["devolucoes"].setText(str(devolvidos))
