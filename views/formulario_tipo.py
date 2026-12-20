from PySide6.QtWidgets import (
    QFormLayout,
    QLineEdit,
    QDialogButtonBox,
)

from models.tipo import Tipo
from utils.dialogo_overlay import DialogoOverlay


class FormularioTipo(DialogoOverlay):

    def __init__(self, tipo=None, parent=None):

        super().__init__(parent)

        self.tipo_original = tipo

        self.setWindowTitle("Editar Tipo" if tipo else "Novo Tipo")

        self.setDialogWidth(400)

        layout = self.conteudo_layout

        formulario = QFormLayout()

        self.campo_nome = QLineEdit()
        self.campo_nome.setPlaceholderText("Digite o nome do tipo")

        formulario.addRow("Nome:", self.campo_nome)

        layout.addLayout(formulario)

        if tipo:
            self.campo_nome.setText(tipo.nome)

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

        if self.tipo_original:
            self.tipo_original.nome = nome
            self.tipo = self.tipo_original

        else:
            self.tipo = Tipo(nome=nome)

        self.accept()
