# views/formulario_autor.py
from PySide6.QtWidgets import (
    QVBoxLayout,
    QFormLayout,
    QLineEdit,
    QDialogButtonBox,
)

from models.autor import Autor
from utils.dialogo_overlay import DialogoOverlay


class FormularioAutor(DialogoOverlay):

    def __init__(self, autor=None, parent=None):

        super().__init__(parent)

        self.autor = autor

        self.setWindowTitle("Editar Autor" if autor else "Novo Autor")

        self.setDialogWidth(550)

        layout = self.conteudo_layout

        formulario = QFormLayout()

        self.campo_nome = QLineEdit()
        self.campo_nome.setPlaceholderText("Digite o nome do autor")

        formulario.addRow("Nome:", self.campo_nome)

        layout.addLayout(formulario)

        # Preencher quando estiver editando
        if autor:
            self.campo_nome.setText(autor.nome)

        # Botões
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

        if self.autor:
            self.autor.nome = nome
        else:
            self.autor = Autor(nome=nome)

        self.accept()
