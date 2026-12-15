import sys
from datetime import datetime

from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QFileDialog,
    QMessageBox,
    QStackedWidget,
)

from repositories.livro_repository import LivroRepository
from services.backup_service import BackupService

from views.livros_view import LivrosView


class JanelaPrincipal(QMainWindow):

    def __init__(self):

        super().__init__()

        # Configurações da janela
        self.setWindowTitle("Sistema de Biblioteca")
        self.resize(1000, 650)

        # Repositório utilizado pelo serviço de backup
        self.repository = LivroRepository()

        # Widget central
        central = QWidget()
        self.setCentralWidget(central)

        layout = QVBoxLayout(central)

        # Área de páginas
        self.paginas = QStackedWidget()

        # Tela de gerenciamento de livros
        self.livros_view = LivrosView()

        self.paginas.addWidget(self.livros_view)

        layout.addWidget(self.paginas, stretch=1)

        # Rodapé
        rodape = QHBoxLayout()

        rodape.addStretch()

        self.btn_backup = QPushButton("💾 Fazer Backup")
        self.btn_backup.clicked.connect(self.fazer_backup)

        self.btn_restaurar = QPushButton("📂 Restaurar Backup")
        self.btn_restaurar.clicked.connect(self.restaurar_backup)

        rodape.addWidget(self.btn_backup)
        rodape.addWidget(self.btn_restaurar)

        layout.addLayout(rodape)

    # --------------------------------------------------
    # Backup
    # --------------------------------------------------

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

            QMessageBox.information(
                self,
                "Operação concluída",
                f"Backup realizado com sucesso!\n\n{arquivo}",
            )

        except Exception as erro:

            QMessageBox.warning(
                self, "Atenção", f"Não foi possível realizar o backup.\n\n{erro}"
            )

    # --------------------------------------------------
    # Restaurar backup
    # --------------------------------------------------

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

            # Atualiza a tela de livros após a restauração
            self.livros_view.carregar_livros()

            mensagem = "Banco de dados restaurado com sucesso!"

            if seguranca:

                mensagem += f"\n\nBackup de segurança:\n{seguranca}"

            else:

                mensagem += (
                    "\n\nNão havia banco anterior. "
                    "A restauração foi realizada diretamente."
                )

            QMessageBox.information(self, "Operação concluída", mensagem)

        except Exception as erro:

            QMessageBox.warning(
                self, "Atenção", f"Não foi possível restaurar o backup.\n\n{erro}"
            )
