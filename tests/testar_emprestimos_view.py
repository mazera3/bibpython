import sys

from PySide6.QtWidgets import QApplication

from views.emprestimos_view import EmprestimosView

app = QApplication(sys.argv)

with open("styles/estilo.qss", "r", encoding="utf-8") as arquivo:
    app.setStyleSheet(arquivo.read())

janela = EmprestimosView()
janela.resize(1100, 650)
janela.show()

sys.exit(app.exec())
