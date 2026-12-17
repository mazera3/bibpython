# views/formulario_editora.py
from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QFormLayout,
    QLineEdit,
    QDialogButtonBox,
)

from models.editora import Editora


class FormularioEditora(QDialog):

    def __init__(self, editora=None, parent=None):
        super().__init__(parent)

        self.editora = editora

        self.setWindowTitle("Editar Editora" if editora else "Nova Editora")
        self.setFixedWidth(400)

        layout = QVBoxLayout(self)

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

        if self.editora:
            self.editora.nome = nome
        else:
            self.editora = Editora(nome=nome)

        self.accept()
