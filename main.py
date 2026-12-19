import sys
from pathlib import Path

from PySide6.QtWidgets import QApplication

from views.janela_principal import JanelaPrincipal

# Inicializando a aplicação
app = QApplication(sys.argv)


def caminho_recurso(caminho):
    if hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS) / caminho

    return Path(__file__).parent / caminho


# Carregando os estilos da aplicação
arquivo_estilo = caminho_recurso("styles/estilo.qss")

with open(arquivo_estilo, "r", encoding="utf-8") as arquivo:
    app.setStyleSheet(arquivo.read())

# Criando a janela principal
janela = JanelaPrincipal()

janela.showMaximized()


# Executando o sistema
sys.exit(app.exec())
