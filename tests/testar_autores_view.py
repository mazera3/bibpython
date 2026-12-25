import sys

from PySide6.QtWidgets import QApplication
from views.autores_view import AutoresView

app = QApplication(sys.argv)

janela = AutoresView()
janela.resize(1000, 600)
janela.show()

sys.exit(app.exec())
