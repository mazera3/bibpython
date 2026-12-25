import sys

from PySide6.QtWidgets import QApplication
from views.editoras_view import EditorasView

app = QApplication(sys.argv)

janela = EditorasView()
janela.resize(1000, 600)
janela.show()

sys.exit(app.exec())
