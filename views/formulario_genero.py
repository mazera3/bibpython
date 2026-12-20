from PySide6.QtWidgets import (
    QFormLayout,
    QLineEdit,
    QDialogButtonBox,
)

from models.genero import Genero
from utils.dialogo_overlay import DialogoOverlay


class FormularioGenero(DialogoOverlay):

    def __init__(self, genero=None, parent=None):

        super().__init__(parent)

        self.genero_original = genero

        self.setWindowTitle("Editar Gênero" if genero else "Novo Gênero")

        self.setDialogWidth(400)

        layout = self.conteudo_layout

        formulario = QFormLayout()

        self.campo_nome = QLineEdit()
        self.campo_nome.setPlaceholderText("Digite o nome do gênero")

        formulario.addRow("Nome:", self.campo_nome)

        layout.addLayout(formulario)

        if genero:
            self.campo_nome.setText(genero.nome)

        botoes = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )

        botoes.accepted.connect(self.salvar)
        botoes.rejected.connect(self.reject)

        layout.addWidget(botoes)

    def salvar(self):

        nome = self.campo_nome.text().strip()

        if not nome:
            self.campo_nome.setFocus()
            return

        if self.genero_original:
            self.genero_original.nome = nome
            self.genero = self.genero_original

        else:
            self.genero = Genero(nome=nome)

        self.accept()
