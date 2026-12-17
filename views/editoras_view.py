# views/editoras_view.py
import sqlite3

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QLineEdit,
    QToolButton,
    QMessageBox,
)

from repositories.editora_repository import EditoraRepository
from views.formulario_editora import FormularioEditora


class EditorasView(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.repository = EditoraRepository()

        layout_principal = QVBoxLayout(self)

        titulo = QLabel("Gerenciamento de Editoras")
        titulo.setStyleSheet("font-size: 24px; font-weight: bold; padding: 15px;")
        layout_principal.addWidget(titulo)

        # Barra de ferramentas
        barra = QHBoxLayout()

        self.btn_novo = QPushButton("Nova Editora")
        self.btn_editar = QPushButton("Editar")
        self.btn_excluir = QPushButton("Excluir")
        self.btn_atualizar = QPushButton("Atualizar")

        self.campo_pesquisa = QLineEdit()
        self.campo_pesquisa.setObjectName("campoPesquisa")
        self.campo_pesquisa.setPlaceholderText("Digite o nome da editora...")

        self.btn_pesquisar = QToolButton()
        self.btn_pesquisar.setText("🔍")
        self.btn_pesquisar.setToolTip("Pesquisar")

        barra.addWidget(self.btn_novo)
        barra.addWidget(self.btn_editar)
        barra.addWidget(self.btn_excluir)
        barra.addStretch()
        barra.addWidget(self.campo_pesquisa)
        barra.addWidget(self.btn_pesquisar)
        barra.addWidget(self.btn_atualizar)

        layout_principal.addLayout(barra)

        # Tabela
        self.tabela = QTableWidget()
        self.tabela.setColumnCount(2)
        self.tabela.setHorizontalHeaderLabels(["ID", "Nome"])

        self.tabela.setAlternatingRowColors(True)

        self.tabela.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tabela.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.tabela.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tabela.verticalHeader().setVisible(False)

        cabecalho = self.tabela.horizontalHeader()
        cabecalho.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        cabecalho.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)

        layout_principal.addWidget(self.tabela)

        # Eventos
        self.btn_novo.clicked.connect(self.novo_editora)
        self.btn_editar.clicked.connect(self.editar_editora)
        self.btn_excluir.clicked.connect(self.excluir_editora)
        self.btn_atualizar.clicked.connect(self.carregar_editoras)
        self.btn_pesquisar.clicked.connect(self.pesquisar_editoras)
        self.campo_pesquisa.returnPressed.connect(self.pesquisar_editoras)

        self.carregar_editoras()

    def carregar_editoras(self):
        editoras = self.repository.listar()
        self.exibir_editoras(editoras)

    def exibir_editoras(self, editoras):
        self.tabela.setRowCount(0)

        for linha, editora in enumerate(editoras):
            self.tabela.insertRow(linha)

            self.tabela.setItem(linha, 0, QTableWidgetItem(str(editora.id)))
            self.tabela.setItem(linha, 1, QTableWidgetItem(editora.nome))

    def novo_editora(self):
        formulario = FormularioEditora(parent=self)

        if formulario.exec():
            self.repository.adicionar(formulario.editora)
            self.carregar_editoras()
            self.mostrar_sucesso("Editora cadastrada com sucesso!")

    def editar_editora(self):
        editora = self.obter_editora_selecionada()

        if not editora:
            self.mostrar_aviso("Selecione uma editora para editar.")
            return

        formulario = FormularioEditora(editora, self)

        if formulario.exec():
            self.repository.atualizar(formulario.editora)
            self.carregar_editoras()
            self.mostrar_sucesso("Editora atualizada com sucesso!")

    def excluir_editora(self):
        editora = self.obter_editora_selecionada()

        if not editora:
            self.mostrar_aviso("Selecione uma editora para excluir.")
            return

        resposta = QMessageBox.question(
            self,
            "Confirmar exclusão",
            f"Deseja realmente excluir a editora '{editora.nome}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if resposta != QMessageBox.StandardButton.Yes:
            return

        try:
            self.repository.excluir(editora.id)
            self.carregar_editoras()
            self.mostrar_sucesso("Editora excluída com sucesso!")

        except sqlite3.IntegrityError:
            self.mostrar_aviso(
                "Esta editora possui livros cadastrados. " "Não é possível excluí-la."
            )

    def obter_editora_selecionada(self):
        linhas = self.tabela.selectionModel().selectedRows()

        if not linhas:
            return None

        linha = linhas[0].row()

        item = self.tabela.item(linha, 0)

        if not item:
            return None

        id_editora = int(item.text())

        return self.repository.buscar(id_editora)

    def pesquisar_editoras(self):
        termo = self.campo_pesquisa.text().strip()

        if not termo:
            self.carregar_editoras()
            return

        editoras = self.repository.buscar_por_nome(termo)
        self.exibir_editoras(editoras)

    def mostrar_sucesso(self, mensagem):
        QMessageBox.information(self, "Sucesso", mensagem)

    def mostrar_aviso(self, mensagem):
        QMessageBox.warning(self, "Atenção", mensagem)
