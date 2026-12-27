# views/formulario_emprestimo.py
from datetime import date, timedelta

from PySide6.QtWidgets import (
    QVBoxLayout,
    QFormLayout,
    QComboBox,
    QDateEdit,
    QDialogButtonBox,
    QLabel,
    QHBoxLayout,
    QLineEdit,
    QCompleter,
)

from PySide6.QtCore import QDate, Qt

from models.emprestimo import Emprestimo
from repositories.livro_repository import LivroRepository
from repositories.leitor_repository import LeitorRepository
from repositories.exemplar_repository import ExemplarRepository
from utils.dialogo_overlay import DialogoOverlay
from repositories.configuracao_repository import ConfiguracaoRepository


class FormularioEmprestimo(DialogoOverlay):

    def __init__(self, parent=None):

        super().__init__(parent)

        self.livros_repository = LivroRepository()
        self.leitores_repository = LeitorRepository()
        self.exemplares_repository = ExemplarRepository()
        self.configuracao_repository = ConfiguracaoRepository()

        self.emprestimo = None

        self.setWindowTitle("Novo Empréstimo")
        self.setDialogWidth(500)

        formulario = QFormLayout()

        # LOCALIZAR EXEMPLAR PELO TOMBO
        self.campo_tombo = QLineEdit()
        self.campo_tombo.setPlaceholderText("Digite ou leia o código...")
        self.campo_tombo.returnPressed.connect(self.localizar_exemplar)

        formulario.addRow("Tombo:", self.campo_tombo)

        # AUTOCOMPLETAR SOMENTE EXEMPLARES DISPONÍVEIS
        tombos = [
            exemplar["tombo"]
            for exemplar in self.exemplares_repository.listar()
            if exemplar["tombo"] and exemplar["status"] == "Disponível"
        ]

        self.completer_tombo = QCompleter(tombos, self)
        self.completer_tombo.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        self.completer_tombo.setFilterMode(Qt.MatchFlag.MatchStartsWith)
        self.completer_tombo.setCompletionMode(
            QCompleter.CompletionMode.PopupCompletion
        )

        self.campo_tombo.setCompleter(self.completer_tombo)

        self.completer_tombo.activated.connect(self.selecionar_tombo)

        # LIVRO LOCALIZADO
        self.label_livro = QLabel("Nenhum exemplar localizado.")

        self.label_livro.setWordWrap(True)
        self.label_livro.setMinimumWidth(300)
        self.label_livro.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        #
        formulario.addRow("Livro:", self.label_livro)

        self.exemplar_selecionado = None

        # --------------------------------------------------
        # LEITORES
        # --------------------------------------------------

        self.campo_leitor = QLineEdit()
        self.campo_leitor.setPlaceholderText(
            "Digite o nome ou a matrícula do leitor..."
        )

        leitores = self.leitores_repository.listar()

        self.leitores_por_texto = {}

        sugestoes_leitores = []

        for leitor in leitores:

            texto = f"{leitor.nome} - Matrícula: {leitor.matricula}"

            sugestoes_leitores.append(texto)

            self.leitores_por_texto[texto] = leitor

        self.completer_leitor = QCompleter(sugestoes_leitores, self)

        self.completer_leitor.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)

        self.completer_leitor.setFilterMode(Qt.MatchFlag.MatchContains)

        self.completer_leitor.setCompletionMode(
            QCompleter.CompletionMode.PopupCompletion
        )

        self.campo_leitor.setCompleter(self.completer_leitor)

        self.completer_leitor.activated.connect(self.selecionar_leitor)

        formulario.addRow("Leitor:", self.campo_leitor)

        self.leitor_selecionado = None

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

        prazo = self.configuracao_repository.obter_prazo_emprestimo()

        data_padrao = date.today() + timedelta(days=prazo)

        self.data_prevista.setDate(
            QDate(data_padrao.year, data_padrao.month, data_padrao.day)
        )

        formulario.addRow("Previsão de devolução:", self.data_prevista)

        self.conteudo_layout.addLayout(formulario)

        # --------------------------------------------------
        # BOTÕES
        # --------------------------------------------------

        botoes = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )

        botao_salvar = botoes.button(QDialogButtonBox.StandardButton.Save)

        botao_salvar.setAutoDefault(False)
        botao_salvar.setDefault(False)

        botoes.accepted.connect(self.salvar)
        botoes.rejected.connect(self.reject)

        self.conteudo_layout.addWidget(botoes)

    # SELECIONAR TOMBO DA LISTA
    def selecionar_tombo(self, tombo):
        self.campo_tombo.setText(tombo)
        self.localizar_exemplar()

    # SELECIONAR LEITOR
    def selecionar_leitor(self, texto):

        leitor = self.leitores_por_texto.get(texto)

        if leitor is None:
            return

        self.leitor_selecionado = leitor

        self.campo_leitor.setText(texto)

    # --------------------------------------------------
    # MENSAGEM DE AVISO
    # --------------------------------------------------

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

    # SALVAR
    def salvar(self):

        exemplar = self.exemplar_selecionado

        if exemplar is None:
            self.mostrar_aviso("Localize um exemplar disponível pelo tombo.")
            self.campo_tombo.setFocus()
            return

        leitor_id = self.leitor_selecionado.id if self.leitor_selecionado else None

        if leitor_id is None:
            self.mostrar_aviso("Selecione um leitor para realizar o empréstimo.")
            self.campo_leitor.setFocus()
            return

        data_emprestimo = self.data_emprestimo.date().toPython()
        data_prevista = self.data_prevista.date().toPython()

        if data_prevista < data_emprestimo:

            self.mostrar_aviso(
                "A previsão de devolução não pode ser anterior " "à data do empréstimo."
            )

            return

        self.emprestimo = Emprestimo(
            livro_id=exemplar.livro_id,
            exemplar_id=exemplar.id,
            leitor_id=leitor_id,
            data_emprestimo=data_emprestimo.isoformat(),
            data_prevista=data_prevista.isoformat(),
        )

        self.accept()

    # LOCALIZAR EXEMPLAR PELO TOMBO
    def localizar_exemplar(self):

        tombo = self.campo_tombo.text().strip()

        self.exemplar_selecionado = None

        if not tombo:
            self.mostrar_aviso("Informe ou leia codigo...")
            self.campo_tombo.setFocus()
            return

        exemplar = self.exemplares_repository.buscar_por_tombo(tombo)

        if exemplar is None:
            self.exemplar_selecionado = None
            self.label_livro.setText("Exemplar não encontrado.")
            self.mostrar_aviso(
                f"Não foi encontrado nenhum exemplar com o tombo {tombo}."
            )
            self.campo_tombo.selectAll()
            self.campo_tombo.setFocus()
            return

        if exemplar.status != "Disponível":
            self.exemplar_selecionado = None
            self.label_livro.setText(
                f"{exemplar.livro_titulo} — Exemplar indisponível."
            )
            self.mostrar_aviso(
                f"O exemplar {tombo} não está disponível.\n"
                f"Situação atual: {exemplar.status}."
            )
            self.campo_tombo.selectAll()
            self.campo_tombo.setFocus()
            return

        self.exemplar_selecionado = exemplar

        self.label_livro.setText(
            f"{exemplar.livro_titulo}\n"
            f"Tombo: {exemplar.tombo}\n"
            f"Situação: Disponível"
        )

        # Facilita a leitura do próximo código
        self.campo_leitor.setFocus()


#
