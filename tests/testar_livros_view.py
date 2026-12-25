import sys
from pathlib import Path

from PySide6.QtWidgets import QApplication
from views.livros_view import LivrosView

app = QApplication(sys.argv)


# Carregando os estilos globais
arquivo_estilo = Path(__file__).parent / "styles" / "estilo.qss"

with open(arquivo_estilo, "r", encoding="utf-8") as arquivo:
    app.setStyleSheet(arquivo.read())


# Criando a tela de livros
janela = LivrosView()
janela.setWindowTitle("Teste - Gerenciamento de Livros")
janela.resize(1000, 650)
janela.show()


sys.exit(app.exec())
