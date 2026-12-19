from datetime import datetime

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QFileDialog,
    QMessageBox,
)
from PySide6.QtCore import Qt
from repositories.livro_repository import LivroRepository
from services.backup_service import BackupService
from views.importacao_view import ImportacaoView


class SistemaView(QWidget):

    def __init__(self):
        super().__init__()

        self.repository = LivroRepository()

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        layout.setSpacing(20)

        titulo = QLabel("Sistema")
        titulo.setStyleSheet("""
            font-size: 24px;
            font-weight: bold;
            padding: 10px;
        """)

        layout.addWidget(titulo)

        descricao = QLabel(
            "Gerenciamento de segurança e manutenção dos dados da biblioteca."
        )
        layout.addWidget(descricao)

        # --------------------------------------------------
        # IMPORTAÇÃO DE DADOS
        # --------------------------------------------------

        self.importacao_view = ImportacaoView(self)

        layout.addWidget(self.importacao_view)

        # Área de operações
        titulo_backup = QLabel("📤 Backup e restauração")

        titulo_backup.setStyleSheet("""
            font-size: 18px;
            font-weight: bold;  
            padding-top: 10px;
        """)

        layout.addWidget(titulo_backup)

        linha_botoes = QHBoxLayout()

        self.btn_backup = QPushButton("💾 Fazer Backup")
        self.btn_backup.clicked.connect(self.fazer_backup)

        self.btn_restaurar = QPushButton("📂 Restaurar Backup")
        self.btn_restaurar.clicked.connect(self.restaurar_backup)

        linha_botoes.addWidget(self.btn_backup)
        linha_botoes.addWidget(self.btn_restaurar)
        linha_botoes.addStretch()

        layout.addLayout(linha_botoes)
        layout.addStretch()

    # --------------------------------------------------
    # BACKUP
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
    # RESTAURAR BACKUP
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

            mensagem = "Banco de dados restaurado com sucesso!"

            if seguranca:
                mensagem += f"\n\nBackup de segurança:\n{seguranca}"
            else:
                mensagem += (
                    "\n\nNão havia banco anterior. "
                    "A restauração foi realizada diretamente."
                )

            QMessageBox.information(self, "Operação concluída", mensagem)

            # Atualiza os dados das demais telas
            janela = self.window()

            janela.inicio_view.atualizar_estatisticas()
            janela.livros_view.carregar_livros()
            janela.leitores_view.carregar_leitores()
            janela.emprestimos_view.carregar_emprestimos()

        except Exception as erro:
            QMessageBox.warning(
                self, "Atenção", f"Não foi possível restaurar o backup.\n\n{erro}"
            )
