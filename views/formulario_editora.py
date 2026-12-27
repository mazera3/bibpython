# views/formulario_editora.py
from PySide6.QtWidgets import (
    QFormLayout,
    QLineEdit,
    QDialogButtonBox,
)

from models.editora import Editora
from utils.dialogo_overlay import DialogoOverlay


class FormularioEditora(DialogoOverlay):

    def __init__(self, editora=None, parent=None):

        super().__init__(parent)

        self.editora_original = editora

        self.setWindowTitle("Editar Editora" if editora else "Nova Editora")

        self.setDialogWidth(550)

        layout = self.conteudo_layout

        formulario = QFormLayout()

        self.campo_nome = QLineEdit()
        self.campo_nome.setPlaceholderText("Digite o nome da editora")

        formulario.addRow("Nome:", self.campo_nome)

        layout.addLayout(formulario)

        if editora:
            self.campo_nome.setText(editora.nome)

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

        if self.editora_original:
            self.editora_original.nome = nome
            self.editora = self.editora_original

        else:
            self.editora = Editora(nome=nome)

        self.accept()
