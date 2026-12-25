from datetime import datetime

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QFileDialog,
    QMessageBox,
    QSpinBox,
    QGroupBox,
    QFormLayout,
    QDialogButtonBox,
)

from PySide6.QtCore import Qt
from repositories.livro_repository import LivroRepository
from services.backup_service import BackupService
from views.importacao_view import ImportacaoView
from repositories.configuracao_repository import ConfiguracaoRepository
from utils.dialogo_overlay import DialogoOverlay
from views.formulario_alterar_pin import FormularioAlterarPin


class SistemaView(QWidget):

    def __init__(self):
        super().__init__()

        self.repository = LivroRepository()

        self.configuracao_repository = ConfiguracaoRepository()

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        layout.setSpacing(20)

        titulo = QLabel("⚒️ Sistema")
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
        # CONFIGURAÇÕES DE SEGURANÇA
        # --------------------------------------------------

        grupo_seguranca = QGroupBox("🔐 Segurança")
        grupo_seguranca.setStyleSheet("""
                    QGroupBox {
                        margin-top: 12px;
                        padding-top: 12px;
                        font-weight: bold;
                    }
        
                    QGroupBox::title {
                        subcontrol-origin: margin;
                        subcontrol-position: top left;
                        left: 12px;
                        padding: 0 6px;
                    }
                """)

        layout_seguranca = QHBoxLayout(grupo_seguranca)

        label_pin = QLabel("PIN de acesso à biblioteca:")

        self.btn_alterar_pin = QPushButton("🔑 Alterar PIN")
        self.btn_alterar_pin.setObjectName("btnAlterarPin")
        self.btn_alterar_pin.setFixedWidth(150)
        self.btn_alterar_pin.clicked.connect(self.abrir_formulario_alterar_pin)

        layout_seguranca.addWidget(label_pin)
        layout_seguranca.addWidget(self.btn_alterar_pin)
        layout_seguranca.addStretch()

        layout.addWidget(grupo_seguranca)

        # --------------------------------------------------
        # CONFIGURAÇÕES DE EMPRÉSTIMOS
        # --------------------------------------------------

        grupo_configuracoes = QGroupBox("⚙️ Configurações de Empréstimos")
        grupo_configuracoes.setStyleSheet("""
            QGroupBox {
                margin-top: 12px;
                padding-top: 12px;
                font-weight: bold;
            }

            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top left;
                left: 12px;
                padding: 0 6px;
            }
        """)

        layout_configuracoes = QHBoxLayout(grupo_configuracoes)

        label_prazo = QLabel("Prazo padrão de empréstimo:")

        self.spin_prazo_emprestimo = QSpinBox()
        self.spin_prazo_emprestimo.setRange(1, 365)
        self.spin_prazo_emprestimo.setSuffix(" dias")
        self.spin_prazo_emprestimo.setFixedWidth(120)

        prazo = self.configuracao_repository.obter_prazo_emprestimo()
        self.spin_prazo_emprestimo.setValue(prazo)

        self.btn_salvar_configuracoes = QPushButton("💾 Salvar")
        self.btn_salvar_configuracoes.setFixedWidth(130)

        self.btn_salvar_configuracoes.clicked.connect(self.salvar_configuracoes)

        layout_configuracoes.addWidget(label_prazo)
        layout_configuracoes.addWidget(self.spin_prazo_emprestimo)
        layout_configuracoes.addWidget(self.btn_salvar_configuracoes)
        layout_configuracoes.addStretch()

        layout.addWidget(grupo_configuracoes)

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
        self.btn_restaurar.setObjectName("btnExcluir")
        self.btn_restaurar.clicked.connect(self.restaurar_backup)

        linha_botoes.addWidget(self.btn_backup)
        linha_botoes.addWidget(self.btn_restaurar)
        linha_botoes.addStretch()

        layout.addLayout(linha_botoes)
        layout.addStretch()

    # --------------------------------------------------
    # ALTERAR PIN DE ACESSO
    # --------------------------------------------------

    def abrir_formulario_alterar_pin(self):

        dialogo = FormularioAlterarPin(self)

        if dialogo.exec() == DialogoOverlay.Accepted:

            self.mostrar_sucesso("PIN de acesso atualizado com sucesso!")

    # SALVAR CONFIGURAÇÕES
    def salvar_configuracoes(self):

        prazo = self.spin_prazo_emprestimo.value()

        try:
            self.configuracao_repository.atualizar_prazo_emprestimo(prazo)

            self.mostrar_sucesso("Configurações salvas com sucesso!")

        except Exception as erro:
            QMessageBox.warning(
                self, "Atenção", f"Não foi possível salvar as configurações.\n\n{erro}"
            )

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

    # MENSAGEM DE SUCESSO
    def mostrar_sucesso(self, texto):

        dialogo = DialogoOverlay(self)
        dialogo.setWindowTitle("Operação concluída")
        dialogo.setDialogWidth(350)

        mensagem = QLabel(texto)
        mensagem.setWordWrap(True)

        dialogo.conteudo_layout.addWidget(mensagem)

        botoes = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok)

        botoes.accepted.connect(dialogo.accept)

        dialogo.conteudo_layout.addWidget(botoes)

        dialogo.exec()
