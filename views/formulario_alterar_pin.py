from PySide6.QtCore import Qt, QRegularExpression
from PySide6.QtGui import QRegularExpressionValidator
from PySide6.QtWidgets import (
    QLabel,
    QLineEdit,
    QPushButton,
    QHBoxLayout,
)

from utils.dialogo_overlay import DialogoOverlay
from services.autenticacao_service import AutenticacaoService


class FormularioAlterarPin(DialogoOverlay):

    def __init__(self, parent=None):

        super().__init__(parent)

        self.service = AutenticacaoService()

        self.setWindowTitle("Alterar PIN de acesso")
        self.setDialogWidth(400)

        self.montar_interface()

    def montar_interface(self):

        layout = self.conteudo_layout

        mensagem = QLabel(
            "Para alterar seu PIN, informe o PIN atual " "e depois cadastre o novo PIN."
        )
        mensagem.setWordWrap(True)
        mensagem.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(mensagem)

        self.campo_pin_atual = self.criar_campo("PIN atual")
        self.campo_novo_pin = self.criar_campo("Novo PIN")
        self.campo_confirmacao = self.criar_campo("Confirme o novo PIN")

        layout.addWidget(self.campo_pin_atual)
        layout.addWidget(self.campo_novo_pin)
        layout.addWidget(self.campo_confirmacao)

        self.label_mensagem = QLabel("")
        self.label_mensagem.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label_mensagem.setWordWrap(True)
        self.label_mensagem.setObjectName("mensagemAutenticacao")

        layout.addWidget(self.label_mensagem)

        botoes = QHBoxLayout()

        self.btn_cancelar = QPushButton("Cancelar")
        self.btn_cancelar.setObjectName("btnCancelar")
        self.btn_cancelar.clicked.connect(self.reject)

        self.btn_salvar = QPushButton("Salvar novo PIN")
        self.btn_salvar.setObjectName("btnEntrar")
        self.btn_salvar.clicked.connect(self.salvar)

        botoes.addWidget(self.btn_cancelar)
        botoes.addWidget(self.btn_salvar)

        layout.addLayout(botoes)

    def criar_campo(self, placeholder):

        campo = QLineEdit()
        campo.setPlaceholderText(placeholder)
        campo.setMaxLength(6)
        campo.setEchoMode(QLineEdit.EchoMode.Password)
        campo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        campo.setObjectName("campoPin")

        validador = QRegularExpressionValidator(
            QRegularExpression(r"\d{0,6}"),
            campo,
        )

        campo.setValidator(validador)

        return campo

    def salvar(self):

        pin_atual = self.campo_pin_atual.text()
        novo_pin = self.campo_novo_pin.text()
        confirmacao = self.campo_confirmacao.text()

        try:

            self.service.alterar_pin(
                pin_atual,
                novo_pin,
                confirmacao,
            )

            self.accept()

        except ValueError as erro:

            self.label_mensagem.setText(str(erro))

            self.campo_novo_pin.clear()
            self.campo_confirmacao.clear()

            self.campo_pin_atual.setFocus()
