from PySide6.QtWidgets import (
    QFormLayout,
    QLineEdit,
    QPlainTextEdit,
    QDialogButtonBox,
    QSizePolicy,
)

from models.genero import Genero
from utils.dialogo_overlay import DialogoOverlay


class FormularioGenero(DialogoOverlay):

    def __init__(self, genero=None, parent=None):

        super().__init__(parent)

        self.cartao.layout().setSpacing(8)
        self.cartao.layout().setContentsMargins(20, 12, 20, 12)

        self.genero_original = genero

        self.setWindowTitle("Editar Gênero" if genero else "Novo Gênero")

        self.setDialogWidth(400)

        layout = self.conteudo_layout
        layout.setSpacing(5)

        formulario = QFormLayout()
        formulario.setContentsMargins(0, 0, 0, 0)
        formulario.setVerticalSpacing(5)

        self.campo_nome = QLineEdit()
        self.campo_nome.setPlaceholderText("Digite o nome do gênero")

        # Campo Descrição
        self.campo_descricao = QPlainTextEdit()
        self.campo_descricao.setPlaceholderText(
            "Digite uma descrição para o gênero (opcional)"
        )
        self.campo_descricao.setMinimumHeight(55)
        self.campo_descricao.setMaximumHeight(55)

        self.campo_descricao.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed
        )
        # *****************************************

        formulario.addRow("Nome:", self.campo_nome)
        formulario.addRow("Descrição:", self.campo_descricao)

        layout.addLayout(formulario)

        # Preencher dados na edição
        if genero:

            self.campo_nome.setText(genero.nome)

            self.campo_descricao.setPlainText(genero.descricao or "")

        # Botões
        botoes = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )

        botoes.accepted.connect(self.salvar)
        botoes.rejected.connect(self.reject)

        layout.addWidget(botoes)

    # --------------------------------------------------
    # Salvar
    # --------------------------------------------------

    def salvar(self):

        nome = self.campo_nome.text().strip()

        descricao = self.campo_descricao.toPlainText().strip()

        if not nome:
            self.campo_nome.setFocus()
            return

        if self.genero_original:

            self.genero_original.nome = nome
            self.genero_original.descricao = descricao

            self.genero = self.genero_original

        else:

            self.genero = Genero(
                nome=nome,
                descricao=descricao,
            )

        self.accept()
