from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from repositories.livro_repository import LivroRepository
from datetime import datetime
from views.janela_relatorios import JanelaRelatorios
from views.formulario_livro import FormularioLivro

from services.backup_service import BackupService

from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QMessageBox,
    QDialog,
    QDialogButtonBox,
    QLineEdit,
    QToolButton,
    QFileDialog,
)


class JanelaPrincipal(QMainWindow):

    def __init__(self):

        super().__init__()

        # Configurações da janela
        self.setWindowTitle("Sistema de Biblioteca")
        self.resize(1000, 650)

        # Widget central
        central = QWidget()
        self.setCentralWidget(central)

        # Layout principal
        layout = QVBoxLayout()
        central.setLayout(layout)

        layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        # Título
        titulo = QLabel("Gerenciamento de Biblioteca")

        titulo.setStyleSheet("""
            font-size: 24px;
            font-weight: bold;
            padding: 15px;
        """)

        layout.addWidget(titulo)

        # Barra de ferramentas
        barra_ferramentas = QHBoxLayout()

        self.repository = LivroRepository()

        # ******* Seção dos Botões **********
        self.btn_relatorios = QPushButton("Relatórios")
        self.btn_relatorios.clicked.connect(self.abrir_relatorios)

        btn_status = QPushButton("Emprestar / Devolver")
        btn_status.clicked.connect(self.alternar_status_livro)

        # Botão Novo Livro
        btn_novo = QPushButton("Novo Livro")
        btn_novo.clicked.connect(self.novo_livro)

        # botão editar
        btn_editar = QPushButton("Editar")
        btn_editar.clicked.connect(self.editar_livro)

        # Botão Atualizar
        btn_atualizar = QPushButton("Atualizar")
        btn_atualizar.clicked.connect(self.limpar_pesquisa)

        # botão excluir
        btn_excluir = QPushButton("Excluir")
        btn_excluir.setObjectName("btnExcluir")
        btn_excluir.clicked.connect(self.excluir_livro)

        # Campo de pesquisa
        self.campo_pesquisa = QLineEdit()
        self.campo_pesquisa.setObjectName("campoPesquisa")
        self.campo_pesquisa.setPlaceholderText("Digite título ou autor...")
        # Ícone de pesquisa
        self.btn_lupa = QToolButton()
        self.btn_lupa.setText("🔍")
        self.btn_lupa.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_lupa.clicked.connect(self.pesquisar_livros)

        # ******************** Barra de Ferramentas **************************************
        # Adicionando os botões à barra
        barra_ferramentas.addWidget(btn_novo)
        barra_ferramentas.addWidget(btn_editar)
        barra_ferramentas.addWidget(btn_excluir)
        barra_ferramentas.addWidget(btn_status)
        # barra_ferramentas.addWidget(self.campo_pesquisa)
        layout_pesquisa = QHBoxLayout()
        layout_pesquisa.addWidget(self.campo_pesquisa)
        layout_pesquisa.addWidget(self.btn_lupa)
        barra_ferramentas.addLayout(layout_pesquisa)

        barra_ferramentas.addWidget(btn_atualizar)
        # relatorios
        barra_ferramentas.addWidget(self.btn_relatorios)

        # Adicionando a barra ao layout principal
        layout.addLayout(barra_ferramentas)

        # Tabela de livros
        self.tabela = QTableWidget()

        # Configurações visuais da tabela
        self.tabela.setAlternatingRowColors(True)

        # Selecionar a linha inteira
        self.tabela.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)

        # Permitir selecionar apenas uma linha
        self.tabela.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)

        # Impedir edição diretamente na tabela
        self.tabela.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)

        # Ocultar numeração das linhas
        self.tabela.verticalHeader().setVisible(False)

        # Quantidade de colunas
        self.tabela.setColumnCount(6)

        # Cabeçalhos
        self.tabela.setHorizontalHeaderLabels(
            ["ID", "Título", "Autor", "ISBN", "Ano", "Status"]
        )
        # largura das colunas da tabela
        cabecalho = self.tabela.horizontalHeader()

        cabecalho.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        cabecalho.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)

        # Adicionando tabela ao layout
        layout.addWidget(self.tabela)
        layout.addWidget(self.tabela, stretch=1)
        # ************* Rodapé *******************
        rodape = QHBoxLayout()

        rodape.addStretch()

        self.btn_backup = QPushButton("💾 Fazer Backup")
        self.btn_backup.clicked.connect(self.fazer_backup)

        self.btn_restaurar = QPushButton("📂 Restaurar Backup")
        self.btn_restaurar.clicked.connect(self.restaurar_backup)

        # Backup e Restauração
        rodape.addWidget(self.btn_backup)
        rodape.addWidget(self.btn_restaurar)

        layout.addLayout(rodape)

        # Carregando os livros ao abrir a aplicação
        self.carregar_livros()

    # carrega os livros: busca todos os livros no banco
    def carregar_livros(self):

        livros = self.repository.listar()

        self.exibir_livros(livros)

    # exibir livros: recebe uma lista e apresenta os resultados na tabela
    def exibir_livros(self, livros):

        self.tabela.setRowCount(len(livros))

        for linha, livro in enumerate(livros):

            self.tabela.setItem(linha, 0, QTableWidgetItem(str(livro.id)))
            self.tabela.setItem(linha, 1, QTableWidgetItem(livro.titulo))
            self.tabela.setItem(linha, 2, QTableWidgetItem(livro.autor))
            self.tabela.setItem(linha, 3, QTableWidgetItem(livro.isbn))
            self.tabela.setItem(linha, 4, QTableWidgetItem(livro.ano))

            # Formatação do status
            item_status = QTableWidgetItem(livro.status)

            item_status.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

            if livro.status == "Disponível":

                item_status.setBackground(QColor("#DCFCE7"))
                item_status.setForeground(QColor("#166534"))

            else:

                item_status.setBackground(QColor("#FFEDD5"))
                item_status.setForeground(QColor("#9A3412"))

            self.tabela.setItem(linha, 5, item_status)

        self.tabela.clearSelection()
        self.tabela.setCurrentCell(-1, -1)

    # metodo novo livro
    def novo_livro(self):

        formulario = FormularioLivro()

        if formulario.exec():

            livro = formulario.livro

            self.repository.adicionar(livro)

            self.carregar_livros()

            self.mostrar_sucesso("Livro cadastrado com sucesso!")

    # metodo editar livro
    def editar_livro(self):

        linha = self.tabela.currentRow()

        if linha < 0:
            self.mostrar_aviso("Selecione um livro para editar.")
            return

        # Recuperando o ID da primeira coluna
        livro_id = int(self.tabela.item(linha, 0).text())

        # Localizando o livro no banco
        livros = self.repository.listar()

        livro = next((item for item in livros if item.id == livro_id), None)

        if not livro:
            return

        # Abrindo formulário preenchido
        formulario = FormularioLivro(livro)

        if formulario.exec():

            self.repository.atualizar(formulario.livro)

            self.carregar_livros()

            self.mostrar_sucesso("Livro atualizado com sucesso!")

    # metodo excluir livros
    def excluir_livro(self):

        linha = self.tabela.currentRow()

        if linha < 0:
            self.mostrar_aviso("Selecione um livro para excluir.")
            return

        livro_id = int(self.tabela.item(linha, 0).text())
        titulo = self.tabela.item(linha, 1).text()

        # Criando a janela de confirmação
        dialogo = QDialog(self)

        dialogo.setWindowTitle("Confirmar exclusão")
        dialogo.setFixedWidth(380)

        layout = QVBoxLayout(dialogo)

        mensagem = QLabel(f"Deseja realmente excluir o livro:\n\n{titulo}?")

        mensagem.setWordWrap(True)
        mensagem.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(mensagem)

        # Botões Sim e Não
        botoes = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Yes | QDialogButtonBox.StandardButton.No
        )

        botoes.accepted.connect(dialogo.accept)
        botoes.rejected.connect(dialogo.reject)

        layout.addWidget(botoes)

        # Exibe a confirmação
        resposta = dialogo.exec()

        if resposta == QDialog.DialogCode.Accepted:

            resultado = self.repository.excluir(livro_id)

            if resultado:
                self.carregar_livros()

                self.mostrar_sucesso("Livro excluído com sucesso!")

            else:
                QMessageBox.warning(
                    self, "Atenção", "Não foi possível excluir o livro."
                )

    # metodo para mensagem de sucesso
    def mostrar_sucesso(self, texto):

        dialogo = QDialog(self)

        dialogo.setWindowTitle("Operação concluída")
        dialogo.setFixedSize(430, 150)

        layout = QHBoxLayout(dialogo)

        # Ícone de informação
        icone = QLabel("✔")
        icone.setStyleSheet("""
            QLabel {
                color: #16a34a;
                font-size: 32px;
                font-weight: bold;
                min-width: 45px;
            }
        """)

        layout.addWidget(icone)

        # Mensagem
        mensagem = QLabel(texto)
        mensagem.setWordWrap(True)
        mensagem.setAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        )

        layout.addWidget(mensagem, 1)

        # Botão OK
        botoes = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok)

        botoes.accepted.connect(dialogo.accept)

        layout.addWidget(botoes)

        dialogo.exec()

    # metodo para mensagem de atenção
    def mostrar_aviso(self, texto):

        dialogo = QDialog(self)

        dialogo.setWindowTitle("Atenção")
        dialogo.setFixedSize(430, 150)

        layout = QHBoxLayout(dialogo)

        # Ícone de atenção
        icone = QLabel("⚠")
        icone.setStyleSheet("""
            QLabel {
                color: #D97706;
                font-size: 32px;
                font-weight: bold;
                min-width: 45px;
            }
        """)

        layout.addWidget(icone)

        # Mensagem
        mensagem = QLabel(texto)
        mensagem.setWordWrap(True)
        mensagem.setAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        )

        layout.addWidget(mensagem, 1)

        # Botão OK
        botoes = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok)

        botoes.accepted.connect(dialogo.accept)

        layout.addWidget(botoes)

        dialogo.exec()

    # metodo pesquisar livros
    def pesquisar_livros(self):

        termo = self.campo_pesquisa.text().strip()

        if not termo:
            self.carregar_livros()
            return

        livros = self.repository.buscar(termo)

        self.exibir_livros(livros)

    # limpar pesquisa
    def limpar_pesquisa(self):

        self.campo_pesquisa.clear()

        self.carregar_livros()

    # Emprestimos
    def alternar_status_livro(self):

        linha = self.tabela.currentRow()

        if linha < 0:
            self.mostrar_aviso("Selecione um livro para emprestar ou devolver.")
            return

        livro_id = int(self.tabela.item(linha, 0).text())

        titulo = self.tabela.item(linha, 1).text()

        status_atual = self.tabela.item(linha, 5).text()

        resultado = self.repository.alternar_status(livro_id)

        if resultado:

            self.carregar_livros()

            if status_atual == "Disponível":

                self.mostrar_sucesso(f"O livro '{titulo}' foi emprestado com sucesso!")

            else:

                self.mostrar_sucesso(f"O livro '{titulo}' foi devolvido com sucesso!")

        else:

            QMessageBox.warning(
                self, "Atenção", "Não foi possível alterar o status do livro."
            )

    # abrir janela de relatorios
    def abrir_relatorios(self):
        janela = JanelaRelatorios()
        janela.exec()

    # metodo fazer backup
    def fazer_backup(self):

        data_hora = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

        nome_arquivo = f"backup_biblioteca_{data_hora}.db"

        caminho, _ = QFileDialog.getSaveFileName(
            self, "Salvar backup", nome_arquivo, "Banco de dados SQLite (*.db)"
        )

        if not caminho:
            return

        if not caminho.lower().endswith(".db"):
            caminho += ".db"

        try:
            backup = BackupService(self.repository.db)
            arquivo = backup.criar_backup(caminho)

            self.mostrar_sucesso(f"Backup realizado com sucesso!\n\n{arquivo}")

        except Exception as erro:
            self.mostrar_aviso(f"Não foi possível realizar o backup.\n\n{erro}")

    # Restaurar backup
    def restaurar_backup(self):

        caminho, _ = QFileDialog.getOpenFileName(
            self, "Selecionar backup", "", "Banco de dados SQLite (*.db)"
        )

        if not caminho:
            return

        resposta = QMessageBox.question(
            self,
            "Confirmar restauração",
            "ATENÇÃO!\n\n"
            "A restauração substituirá todos os dados atuais "
            "pelos dados do backup selecionado.\n\n"
            "Um backup de segurança do banco atual será criado "
            "automaticamente.\n\n"
            "Deseja realmente continuar?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if resposta != QMessageBox.StandardButton.Yes:
            return

        try:
            backup = BackupService(self.repository.db)

            seguranca = backup.restaurar_backup(caminho)

            self.carregar_livros()

            mensagem = "Banco de dados restaurado com sucesso!"

            if seguranca:
                mensagem += f"\n\nBackup de segurança:\n{seguranca}"
            else:
                mensagem += (
                    "\n\nNão havia banco anterior. "
                    "A restauração foi realizada diretamente."
                )

            self.mostrar_sucesso(mensagem)

        except Exception as erro:
            self.mostrar_aviso(f"Não foi possível restaurar o backup.\n\n{erro}")
