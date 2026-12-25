import sys

from PySide6.QtWidgets import QApplication

from views.leitores_view import LeitoresView

app = QApplication(sys.argv)

with open("styles/estilo.qss", "r", encoding="utf-8") as arquivo:
    app.setStyleSheet(arquivo.read())

janela = LeitoresView()
janela.resize(1000, 650)
janela.show()

sys.exit(app.exec())
