import sys

from pathlib import Path

from PySide6.QtWidgets import QApplication

from views.janela_principal import JanelaPrincipal

# Inicializando a aplicação
app = QApplication(sys.argv)

# Carregando os estilos da aplicação
arquivo_estilo = Path(__file__).parent / "styles" / "estilo.qss"

with open(arquivo_estilo, "r", encoding="utf-8") as arquivo:
    app.setStyleSheet(arquivo.read())

# Criando a janela principal
janela = JanelaPrincipal()

janela.show()


# Executando o sistema
sys.exit(app.exec())
