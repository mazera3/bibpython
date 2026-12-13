import sys

from PySide6.QtWidgets import QApplication

from views.janela_principal import JanelaPrincipal

# Inicializando a aplicação
app = QApplication(sys.argv)


# Criando a janela principal
janela = JanelaPrincipal()

janela.show()


# Executando o sistema
sys.exit(app.exec())
