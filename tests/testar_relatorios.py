import sys

from PySide6.QtWidgets import QApplication

from views.janela_relatorios import JanelaRelatorios

app = QApplication(sys.argv)

janela = JanelaRelatorios()

janela.show()

sys.exit(app.exec())
