from PySide6.QtCore import Qt, QTimer, QRegularExpression
from PySide6.QtGui import QRegularExpressionValidator
from PySide6.QtWidgets import (
    QLabel,
    QLineEdit,
    QPushButton,
    QHBoxLayout,
)

from utils.dialogo_overlay import DialogoOverlay
from services.autenticacao_service import AutenticacaoService


class TelaAutenticacao(DialogoOverlay):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.service = AutenticacaoService()

        self.primeiro_acesso = not self.service.pin_configurado()

        self.tentativas = 0
        self.max_tentativas = 5
        self.tempo_bloqueio = 30
        self.tempo_restante = 0

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.atualizar_bloqueio)

        self.setWindowTitle("Autenticação")
        self.setDialogWidth(380)

        self.montar_interface()

        QTimer.singleShot(100, self.campo_pin.setFocus)

    # --------------------------------------------------
    # INTERFACE
    # --------------------------------------------------

    def montar_interface(self):

        layout = self.conteudo_layout

        titulo = QLabel("BIBLIOTECA EEB. F. MAZZOLA")
        titulo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        titulo.setObjectName("tituloAutenticacao")

        subtitulo = QLabel(
            "Crie seu PIN de acesso"
            if self.primeiro_acesso
            else "Informe seu PIN para continuar"
        )

        subtitulo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitulo.setObjectName("subtituloAutenticacao")

        layout.addWidget(titulo)
        layout.addWidget(subtitulo)

        self.campo_pin = self.criar_campo_pin("PIN de 6 dígitos")
        layout.addWidget(self.campo_pin)

        self.campo_confirmacao = None

        if self.primeiro_acesso:

            self.campo_confirmacao = self.criar_campo_pin("Confirme seu PIN")

            layout.addWidget(self.campo_confirmacao)

        self.label_mensagem = QLabel("")
        self.label_mensagem.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label_mensagem.setWordWrap(True)
        self.label_mensagem.setObjectName("mensagemAutenticacao")

        layout.addWidget(self.label_mensagem)

        # Botões
        botoes = QHBoxLayout()
        botoes.setSpacing(10)

        self.btn_cancelar = QPushButton("Cancelar")
        self.btn_cancelar.setObjectName("btnCancelar")
        self.btn_cancelar.clicked.connect(self.reject)

        self.btn_entrar = QPushButton(
            "Cadastrar PIN" if self.primeiro_acesso else "Entrar"
        )

        self.btn_entrar.setObjectName("btnEntrar")
        self.btn_entrar.clicked.connect(self.autenticar)

        botoes.addWidget(self.btn_cancelar)
        botoes.addWidget(self.btn_entrar)

        layout.addLayout(botoes)

    # --------------------------------------------------
    # CAMPO PIN
    # --------------------------------------------------

    def criar_campo_pin(self, placeholder):

        campo = QLineEdit()

        campo.setPlaceholderText(placeholder)
        campo.setMaxLength(6)

        campo.setEchoMode(QLineEdit.EchoMode.Password)

        campo.setAlignment(Qt.AlignmentFlag.AlignCenter)

        campo.setObjectName("campoPin")

        validador = QRegularExpressionValidator(QRegularExpression(r"\d{0,6}"), campo)

        campo.setValidator(validador)
        campo.returnPressed.connect(self.autenticar)

        return campo

    # --------------------------------------------------
    # AUTENTICAÇÃO
    # --------------------------------------------------

    def autenticar(self):

        pin = self.campo_pin.text()

        if self.primeiro_acesso:

            confirmacao = self.campo_confirmacao.text()

            try:

                self.service.cadastrar_pin(pin, confirmacao)

                self.accept()

            except ValueError as erro:

                self.label_mensagem.setText(str(erro))

                self.campo_pin.clear()
                self.campo_confirmacao.clear()
                self.campo_pin.setFocus()

            return

        if self.tentativas >= self.max_tentativas:
            return

        try:

            if self.service.verificar_pin(pin):

                self.accept()

            else:

                self.tentativas += 1

                restantes = self.max_tentativas - self.tentativas

                self.label_mensagem.setText(
                    f"PIN incorreto. Tentativas restantes: {restantes}"
                )

                self.campo_pin.clear()
                self.campo_pin.setFocus()

                if self.tentativas >= self.max_tentativas:
                    self.iniciar_bloqueio()

        except ValueError as erro:

            self.label_mensagem.setText(str(erro))
            self.campo_pin.clear()

    # --------------------------------------------------
    # BLOQUEIO TEMPORÁRIO
    # --------------------------------------------------

    def iniciar_bloqueio(self):

        self.tempo_restante = self.tempo_bloqueio

        self.campo_pin.setEnabled(False)
        self.btn_entrar.setEnabled(False)

        self.atualizar_bloqueio()

        self.timer.start(1000)

    def atualizar_bloqueio(self):

        self.label_mensagem.setText(
            f"Muitas tentativas incorretas.\n"
            f"Tente novamente em {self.tempo_restante} segundos."
        )

        self.tempo_restante -= 1

        if self.tempo_restante < 0:

            self.timer.stop()

            self.tentativas = 0

            self.campo_pin.setEnabled(True)
            self.btn_entrar.setEnabled(True)

            self.label_mensagem.setText("Você já pode tentar novamente.")

            self.campo_pin.clear()
            self.campo_pin.setFocus()
