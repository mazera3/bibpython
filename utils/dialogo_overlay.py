from PySide6.QtCore import Qt, QEvent, QEventLoop
from PySide6.QtWidgets import (
    QWidget,
    QFrame,
    QLabel,
    QVBoxLayout,
    QApplication,
    QDialogButtonBox,
)

from PySide6.QtGui import QKeyEvent


class DialogoOverlay(QWidget):

    Accepted = 1
    Rejected = 0

    def __init__(self, parent=None):

        super().__init__(parent)

        self._resultado = self.Rejected
        self._loop = None

        self.setObjectName("dialogoOverlay")

        self.setStyleSheet("""
            QWidget#dialogoOverlay {
                background-color: rgba(0, 0, 0, 90);
            }

            QFrame#cartaoDialogo {
            background-color: #F3F4F6;
            border: 1px solid #d1d5db;
            border-radius: 10px;
            }

            QLabel#tituloDialogo {
                font-size: 17px;
                font-weight: bold;
                color: #1f2937;
                border: none;
                background: transparent;
            }
        """)

        # Layout que centraliza o cartão
        layout_overlay = QVBoxLayout(self)
        layout_overlay.setContentsMargins(0, 0, 0, 0)
        layout_overlay.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Cartão
        self.cartao = QFrame()
        self.cartao.setObjectName("cartaoDialogo")

        layout_cartao = QVBoxLayout(self.cartao)
        layout_cartao.setContentsMargins(25, 20, 25, 20)
        layout_cartao.setSpacing(15)

        # Título
        self.titulo = QLabel()
        self.titulo.setObjectName("tituloDialogo")

        layout_cartao.addWidget(self.titulo)

        # Área de conteúdo do formulário
        self.conteudo_layout = QVBoxLayout()
        self.conteudo_layout.setSpacing(12)

        layout_cartao.addLayout(self.conteudo_layout)

        layout_overlay.addWidget(self.cartao)

        # Monitorar redimensionamento da tela pai
        if parent:
            parent.installEventFilter(self)

    def setWindowTitle(self, texto):

        self.titulo.setText(texto)

    def setDialogWidth(self, largura):

        self.cartao.setFixedWidth(largura)

    def exec(self):

        if not self.parentWidget():
            return self.Rejected

        self._resultado = self.Rejected

        self.setGeometry(self.parentWidget().rect())

        self.raise_()
        self.show()

        self._instalar_filtro_teclado()

        self._loop = QEventLoop()
        self._loop.exec()

        self.remover_filtros()

        return self._resultado

    def accept(self):

        self._resultado = self.Accepted

        self.remover_filtros()

        self.close()

        if self._loop and self._loop.isRunning():
            self._loop.quit()

    def reject(self):

        self._resultado = self.Rejected

        self.remover_filtros()

        self.close()

        if self._loop and self._loop.isRunning():
            self._loop.quit()

    def _instalar_filtro_teclado(self):

        QApplication.instance().installEventFilter(self)

    def eventFilter(self, watched, event):

        if event.type() == QEvent.Type.KeyPress and self.isVisible():

            if event.key() == Qt.Key.Key_Escape:
                self.reject()
                return True

            if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):

                # Formulários
                if hasattr(self, "salvar"):
                    self.salvar()
                    return True

                # Caixas de mensagem
                botoes = self.findChildren(QDialogButtonBox)

                for caixa in botoes:

                    # Prioridade para OK ou Sim
                    for tipo in (
                        QDialogButtonBox.StandardButton.Ok,
                        QDialogButtonBox.StandardButton.Yes,
                    ):

                        botao = caixa.button(tipo)

                        if botao and botao.isVisible() and botao.isEnabled():
                            botao.click()
                            return True

        if watched == self.parentWidget() and event.type() == QEvent.Type.Resize:
            self.setGeometry(self.parentWidget().rect())

        return super().eventFilter(watched, event)

    def remover_filtros(self):

        app = QApplication.instance()

        if app:
            app.removeEventFilter(self)

        if self.parentWidget():
            self.parentWidget().removeEventFilter(self)

    def closeEvent(self, event):

        self.remover_filtros()

        if self._loop and self._loop.isRunning():
            self._loop.quit()

        super().closeEvent(event)
