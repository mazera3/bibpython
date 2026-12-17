# views/formulario_livro.py
from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QFormLayout,
    QLineEdit,
    QComboBox,
    QPushButton,
    QHBoxLayout,
    QMessageBox,
    QPlainTextEdit,
)

from models.livro import Livro

from repositories.autor_repository import AutorRepository
from repositories.editora_repository import EditoraRepository


class FormularioLivro(QDialog):

    def __init__(self, livro=None, parent=None):

        super().__init__(parent)

        self.livro = livro

        self.autor_repository = AutorRepository()
        self.editora_repository = EditoraRepository()

        self.setWindowTitle("Editar Livro" if livro else "Cadastro de Livro")
        self.resize(450, 340)

        # Layout principal
        layout = QVBoxLayout(self)

        # Formulário
        formulario = QFormLayout()

        self.campo_titulo = QLineEdit()
        self.campo_codigo = QLineEdit()

        self.combo_autor = QComboBox()
        self.combo_editora = QComboBox()

        self.campo_isbn = QLineEdit()
        self.campo_ano = QLineEdit()

        self.campo_sinopse = QPlainTextEdit()
        self.campo_sinopse.setPlaceholderText("Digite a sinopse do livro...")
        self.campo_sinopse.setMaximumHeight(100)

        # Carregar autores
        self.combo_autor.addItem("Selecione um autor...", None)

        for autor in self.autor_repository.listar():
            self.combo_autor.addItem(autor.nome, autor.id)

        # Carregar editoras
        self.combo_editora.addItem("Nenhuma editora", None)

        for editora in self.editora_repository.listar():
            self.combo_editora.addItem(editora.nome, editora.id)

        # Campos do formulário
        formulario.addRow("Título:", self.campo_titulo)
        formulario.addRow("Código (estante/prateleira):", self.campo_codigo)
        formulario.addRow("Autor:", self.combo_autor)
        formulario.addRow("Editora:", self.combo_editora)
        formulario.addRow("ISBN:", self.campo_isbn)
        formulario.addRow("Ano:", self.campo_ano)
        formulario.addRow("Sinopse:", self.campo_sinopse)

        layout.addLayout(formulario)

        # Preencher dados na edição
        if livro:

            self.campo_titulo.setText(livro.titulo)
            self.campo_codigo.setText(livro.codigo or "")
            self.campo_isbn.setText(livro.isbn or "")
            self.campo_ano.setText(livro.ano or "")
            self.campo_sinopse.setPlainText(livro.sinopse or "")

            indice_autor = self.combo_autor.findData(livro.id_autor)

            if indice_autor >= 0:
                self.combo_autor.setCurrentIndex(indice_autor)

            indice_editora = self.combo_editora.findData(livro.id_editora)

            if indice_editora >= 0:
                self.combo_editora.setCurrentIndex(indice_editora)

        # Botões
        botoes = QHBoxLayout()

        btn_salvar = QPushButton("Salvar")
        btn_cancelar = QPushButton("Cancelar")

        botoes.addWidget(btn_salvar)
        botoes.addWidget(btn_cancelar)

        layout.addLayout(botoes)

        # Eventos
        btn_salvar.clicked.connect(self.salvar)
        btn_cancelar.clicked.connect(self.reject)

    def salvar(self):

        titulo = self.campo_titulo.text().strip()
        codigo = self.campo_codigo.text().strip().upper()

        id_autor = self.combo_autor.currentData()
        id_editora = self.combo_editora.currentData()

        if not titulo:
            QMessageBox.warning(self, "Atenção", "Informe o título do livro.")
            self.campo_titulo.setFocus()
            return

        if not codigo:
            QMessageBox.warning(
                self, "Atenção", "Informe o código da estante/prateleira."
            )
            self.campo_codigo.setFocus()
            return

        if id_autor is None:
            QMessageBox.warning(self, "Atenção", "Selecione o autor do livro.")
            self.combo_autor.setFocus()
            return

        id_livro = self.livro.id if self.livro else None

        status_atual = self.livro.status if self.livro else "Disponível"

        sinopse = self.campo_sinopse.toPlainText().strip()

        self.livro = Livro(
            id=id_livro,
            titulo=titulo,
            id_autor=id_autor,
            id_editora=id_editora,
            isbn=self.campo_isbn.text().strip(),
            ano=self.campo_ano.text().strip(),
            codigo=codigo,
            sinopse=sinopse,
            status=status_atual,
        )

        self.accept()
