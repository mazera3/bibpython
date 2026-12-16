from datetime import date, timedelta

from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QFormLayout,
    QComboBox,
    QDateEdit,
    QDialogButtonBox,
    QMessageBox,
)

from PySide6.QtCore import QDate

from models.emprestimo import Emprestimo
from repositories.livro_repository import LivroRepository
from repositories.leitor_repository import LeitorRepository


class FormularioEmprestimo(QDialog):

    def __init__(self, parent=None):

        super().__init__(parent)

        self.livros_repository = LivroRepository()
        self.leitores_repository = LeitorRepository()

        self.emprestimo = None

        self.setWindowTitle("Novo Empréstimo")
        self.setFixedWidth(480)

        layout = QVBoxLayout(self)

        formulario = QFormLayout()

        # --------------------------------------------------
        # LIVROS DISPONÍVEIS
        # --------------------------------------------------

        self.combo_livros = QComboBox()

        livros = self.livros_repository.listar()

        for livro in livros:

            if livro.status == "Disponível":

                texto = f"{livro.titulo} - {livro.autor}"

                self.combo_livros.addItem(texto, livro.id)

        formulario.addRow("Livro:", self.combo_livros)

        # --------------------------------------------------
        # LEITORES
        # --------------------------------------------------

        self.combo_leitores = QComboBox()

        leitores = self.leitores_repository.listar()

        for leitor in leitores:

            texto = f"{leitor.nome} - Matrícula: {leitor.matricula}"

            self.combo_leitores.addItem(texto, leitor.id)

        formulario.addRow("Leitor:", self.combo_leitores)

        # --------------------------------------------------
        # DATA DO EMPRÉSTIMO
        # --------------------------------------------------

        self.data_emprestimo = QDateEdit()

        self.data_emprestimo.setCalendarPopup(True)
        self.data_emprestimo.setDisplayFormat("dd/MM/yyyy")
        self.data_emprestimo.setDate(QDate.currentDate())

        formulario.addRow("Data do empréstimo:", self.data_emprestimo)

        # --------------------------------------------------
        # DATA PREVISTA
        # --------------------------------------------------

        self.data_prevista = QDateEdit()

        self.data_prevista.setCalendarPopup(True)
        self.data_prevista.setDisplayFormat("dd/MM/yyyy")

        data_padrao = date.today() + timedelta(days=14)

        self.data_prevista.setDate(
            QDate(data_padrao.year, data_padrao.month, data_padrao.day)
        )

        formulario.addRow("Previsão de devolução:", self.data_prevista)

        layout.addLayout(formulario)

        # --------------------------------------------------
        # BOTÕES
        # --------------------------------------------------

        botoes = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )

        botoes.accepted.connect(self.salvar)
        botoes.rejected.connect(self.reject)

        layout.addWidget(botoes)

    # --------------------------------------------------
    # SALVAR
    # --------------------------------------------------

    def salvar(self):

        livro_id = self.combo_livros.currentData()
        leitor_id = self.combo_leitores.currentData()

        if livro_id is None:
            QMessageBox.warning(
                self, "Atenção", "Não existem livros disponíveis para empréstimo."
            )
            return

        if leitor_id is None:
            QMessageBox.warning(self, "Atenção", "Não existem leitores cadastrados.")
            return

        data_emprestimo = self.data_emprestimo.date().toPython()
        data_prevista = self.data_prevista.date().toPython()

        if data_prevista < data_emprestimo:

            QMessageBox.warning(
                self,
                "Atenção",
                "A previsão de devolução não pode ser anterior à data do empréstimo.",
            )

            return

        self.emprestimo = Emprestimo(
            livro_id=livro_id,
            leitor_id=leitor_id,
            data_emprestimo=data_emprestimo.isoformat(),
            data_prevista=data_prevista.isoformat(),
        )

        self.accept()
