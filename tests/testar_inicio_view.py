import sys

from PySide6.QtWidgets import QApplication

from views.inicio_view import InicioView

app = QApplication(sys.argv)

with open("styles/estilo.qss", "r", encoding="utf-8") as arquivo:
    app.setStyleSheet(arquivo.read())

janela = InicioView()

janela.resize(1100, 700)
janela.show()

sys.exit(app.exec())
