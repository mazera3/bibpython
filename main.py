import sys
from pathlib import Path
from utils.recursos import caminho_recurso
from PySide6.QtWidgets import QApplication, QWidget
from database.conexao import BancoDados
from views.tela_autenticacao import TelaAutenticacao
from views.janela_principal import JanelaPrincipal

# Inicializando a aplicação
app = QApplication(sys.argv)

app.setQuitOnLastWindowClosed(False)

# Carregando os estilos da aplicação
arquivo_estilo = caminho_recurso("styles/estilo.qss")

with open(arquivo_estilo, "r", encoding="utf-8") as arquivo:
    app.setStyleSheet(arquivo.read())


# Garantindo que o banco e as migrations estejam inicializados
banco = BancoDados()


# Criando a janela hospedeira do overlay
hospedeiro = QWidget()
hospedeiro.setWindowTitle("Biblioteca EEB. F. Mazzola")
hospedeiro.showMaximized()

# Exibindo a autenticação centralizada
tela_autenticacao = TelaAutenticacao(hospedeiro)

resultado = tela_autenticacao.exec()


# Fechando a autenticação e a janela hospedeira
tela_autenticacao.deleteLater()
hospedeiro.close()

if resultado != 1:
    sys.exit(0)


# Criando a janela principal somente após autenticação
janela = JanelaPrincipal()

janela.showMaximized()

app.setQuitOnLastWindowClosed(True)

# Executando o sistema
sys.exit(app.exec())
