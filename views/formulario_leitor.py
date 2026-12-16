from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QFormLayout,
    QLineEdit,
    QDialogButtonBox,
    QMessageBox,
)

from models.leitor import Leitor


class FormularioLeitor(QDialog):

    def __init__(self, leitor=None, parent=None):

        super().__init__(parent)

        self.leitor_original = leitor

        self.setWindowTitle("Novo Leitor" if leitor is None else "Editar Leitor")
        self.setFixedWidth(420)

        layout = QVBoxLayout(self)

        formulario = QFormLayout()

        self.campo_nome = QLineEdit()
        self.campo_nome.setPlaceholderText("Nome completo")

        self.campo_matricula = QLineEdit()
        self.campo_matricula.setPlaceholderText("Número da matrícula")

        self.campo_data = QLineEdit()
        self.campo_data.setPlaceholderText("DD/MM/AAAA")

        formulario.addRow("Nome:", self.campo_nome)
        formulario.addRow("Matrícula:", self.campo_matricula)
        formulario.addRow("Data:", self.campo_data)

        layout.addLayout(formulario)

        botoes = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )

        botoes.accepted.connect(self.salvar)
        botoes.rejected.connect(self.reject)

        layout.addWidget(botoes)

        if leitor is not None:
            self.carregar_dados(leitor)

    def carregar_dados(self, leitor):

        self.campo_nome.setText(leitor.nome)
        self.campo_matricula.setText(leitor.matricula)
        self.campo_data.setText(leitor.data or "")

    def salvar(self):

        nome = self.campo_nome.text().strip()
        matricula = self.campo_matricula.text().strip()
        data = self.campo_data.text().strip()

        if not nome:
            QMessageBox.warning(self, "Atenção", "Informe o nome do leitor.")
            self.campo_nome.setFocus()
            return

        if not matricula:
            QMessageBox.warning(self, "Atenção", "Informe a matrícula do leitor.")
            self.campo_matricula.setFocus()
            return

        self.leitor = Leitor(
            id=self.leitor_original.id if self.leitor_original else None,
            nome=nome,
            matricula=matricula,
            data=data,
        )

        self.accept()
