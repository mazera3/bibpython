import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from PySide6.QtWidgets import QApplication
from views.tela_autenticacao import TelaAutenticacao

app = QApplication(sys.argv)

tela = TelaAutenticacao()

if tela.exec():
    print("Autenticação realizada com sucesso!")
else:
    print("Autenticação cancelada.")

sys.exit(0)
