# views.formulario_leitor
from PySide6.QtWidgets import (
    QFormLayout,
    QLineEdit,
    QComboBox,
    QDialogButtonBox,
    QLabel,
)
from PySide6.QtGui import QRegularExpressionValidator
from PySide6.QtCore import QRegularExpression

from models.leitor import Leitor
from utils.dialogo_overlay import DialogoOverlay
from datetime import datetime
from utils.constantes import OPCOES_SEXO, TIPOS_LEITOR


class FormularioLeitor(DialogoOverlay):

    def __init__(self, leitor=None, parent=None):

        super().__init__(parent)

        self.leitor_original = leitor

        self.setWindowTitle("Novo Leitor" if leitor is None else "Editar Leitor")
        self.setDialogWidth(460)

        layout = self.conteudo_layout

        formulario = QFormLayout()

        # Nome
        self.campo_nome = QLineEdit()
        self.campo_nome.setPlaceholderText("Nome completo")

        # Matrícula
        self.campo_matricula = QLineEdit()
        self.campo_matricula.setPlaceholderText("Número da matrícula")

        # Sexo
        self.combo_sexo = QComboBox()
        self.combo_sexo.addItems(OPCOES_SEXO)

        # Telefone
        self.campo_telefone = QLineEdit()
        self.campo_telefone.setInputMask("(00) 00000-0000;_")
        self.campo_telefone.setPlaceholderText("(00) 00000-0000")

        # E-mail
        self.campo_email = QLineEdit()
        self.campo_email.setPlaceholderText("email@exemplo.com")

        validador_email = QRegularExpressionValidator(
            QRegularExpression(r"^[\w.!#$%&'*+/=?^`{|}~-]+@[\w-]+(?:\.[\w-]+)+$"),
            self.campo_email,
        )

        self.campo_email.setValidator(validador_email)

        # Tipo de leitor
        self.combo_tipo_leitor = QComboBox()
        self.combo_tipo_leitor.addItems(TIPOS_LEITOR)

        # Data
        self.campo_data = QLineEdit()
        self.campo_data.setInputMask("99/99/9999;_")
        self.campo_data.setPlaceholderText("DD/MM/AAAA")

        formulario.addRow("Nome:", self.campo_nome)
        formulario.addRow("Matrícula:", self.campo_matricula)
        formulario.addRow("Sexo:", self.combo_sexo)
        formulario.addRow("Telefone:", self.campo_telefone)
        formulario.addRow("E-mail:", self.campo_email)
        formulario.addRow("Tipo de leitor:", self.combo_tipo_leitor)
        formulario.addRow("Data:", self.campo_data)

        layout.addLayout(formulario)

        botoes = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )

        botoes.accepted.connect(self.salvar)
        botoes.rejected.connect(self.reject)

        botao_salvar = botoes.button(QDialogButtonBox.StandardButton.Save)

        botao_salvar.setDefault(True)
        botao_salvar.setAutoDefault(True)

        layout.addWidget(botoes)

        if leitor is not None:
            self.carregar_dados(leitor)

    def carregar_dados(self, leitor):

        self.campo_nome.setText(leitor.nome)
        self.campo_matricula.setText(leitor.matricula)

        # Converter data ISO para formato brasileiro
        data = leitor.data or ""

        if data:
            try:
                data = datetime.strptime(data, "%Y-%m-%d").strftime("%d/%m/%Y")
            except ValueError:
                try:
                    datetime.strptime(data, "%d/%m/%Y")
                except ValueError:
                    data = ""

        self.campo_data.setText(data)

        self.campo_telefone.setText(leitor.telefone or "")
        self.campo_email.setText(leitor.email or "")

        self.combo_sexo.setCurrentText(leitor.sexo if leitor.sexo else OPCOES_SEXO[2])

        self.combo_tipo_leitor.setCurrentText(
            leitor.tipo_leitor if leitor.tipo_leitor else TIPOS_LEITOR[0]
        )

    def mostrar_aviso(self, texto):

        dialogo = DialogoOverlay(self)

        dialogo.setWindowTitle("Atenção")
        dialogo.setDialogWidth(380)

        mensagem = QLabel(texto)
        mensagem.setWordWrap(True)

        dialogo.conteudo_layout.addWidget(mensagem)

        botoes = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok)
        botoes.accepted.connect(dialogo.accept)

        dialogo.conteudo_layout.addWidget(botoes)

        dialogo.exec()

    def salvar(self):

        nome = self.campo_nome.text().strip()
        matricula = self.campo_matricula.text().strip()

        # Converter data brasileira para ISO
        data_digitada = self.campo_data.text().replace("_", "").strip()

        data = ""

        if data_digitada.replace("/", ""):
            try:
                data = datetime.strptime(data_digitada, "%d/%m/%Y").strftime("%Y-%m-%d")

            except ValueError:
                self.mostrar_aviso("Informe uma data válida no formato DD/MM/AAAA.")
                self.campo_data.setFocus()
                return

        # Telefone
        telefone_digitado = self.campo_telefone.text()

        import re

        telefone = re.sub(r"\D", "", telefone_digitado)

        if telefone:
            telefone = telefone_digitado
        else:
            telefone = ""

        # E-mail
        email = self.campo_email.text().strip()

        sexo = self.combo_sexo.currentText()
        tipo_leitor = self.combo_tipo_leitor.currentText()

        if not nome:
            self.mostrar_aviso("Informe o nome do leitor.")
            self.campo_nome.setFocus()
            return

        if not matricula:
            self.mostrar_aviso("Informe a matrícula do leitor.")
            self.campo_matricula.setFocus()
            return

        # Validar e-mail
        if email:
            padrao_email = r"^[\w.+-]+@[\w-]+(?:\.[\w-]+)+$"

            if not re.match(padrao_email, email):
                self.mostrar_aviso("Informe um endereço de e-mail válido.")
                self.campo_email.setFocus()
                return

        # Validar telefone
        if telefone:
            numeros = re.sub(r"\D", "", telefone)

            if len(numeros) not in (10, 11):
                self.mostrar_aviso(
                    "Informe um telefone válido com DDD e 10 ou 11 dígitos."
                )
                self.campo_telefone.setFocus()
                return

        self.leitor = Leitor(
            id=self.leitor_original.id if self.leitor_original else None,
            nome=nome,
            matricula=matricula,
            data=data,
            sexo=sexo,
            telefone=telefone,
            email=email,
            tipo_leitor=tipo_leitor,
        )

        self.accept()
