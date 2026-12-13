from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QFormLayout,
    QLineEdit,
    QPushButton,
    QHBoxLayout,
    QMessageBox,
)

from models.livro import Livro


class FormularioLivro(QDialog):

    def __init__(self, livro=None):

        super().__init__()

        self.setWindowTitle("Cadastro de Livro")
        self.resize(400, 250)

        # Layout principal
        layout = QVBoxLayout()
        self.setLayout(layout)

        # Formulário
        formulario = QFormLayout()

        self.campo_titulo = QLineEdit()
        self.campo_autor = QLineEdit()
        self.campo_isbn = QLineEdit()
        self.campo_ano = QLineEdit()

        formulario.addRow("Título:", self.campo_titulo)
        formulario.addRow("Autor:", self.campo_autor)
        formulario.addRow("ISBN:", self.campo_isbn)
        formulario.addRow("Ano:", self.campo_ano)

        layout.addLayout(formulario)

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

        self.livro = None

        # Se recebeu um livro, preencher os campos
        if livro:

            self.campo_titulo.setText(livro.titulo)
            self.campo_autor.setText(livro.autor)
            self.campo_isbn.setText(livro.isbn)
            self.campo_ano.setText(livro.ano)

            self.livro = livro

            self.setWindowTitle("Editar Livro")

    def salvar(self):

        titulo = self.campo_titulo.text().strip()
        autor = self.campo_autor.text().strip()

        if not titulo or not autor:

            QMessageBox.warning(self, "Atenção", "Informe o título e o autor do livro.")

            return

        id_livro = self.livro.id if self.livro else None

        status_atual = self.livro.status if self.livro else "Disponível"

        self.livro = Livro(
            id=id_livro,
            titulo=titulo,
            autor=autor,
            isbn=self.campo_isbn.text().strip(),
            ano=self.campo_ano.text().strip(),
            status=status_atual,
        )

        self.accept()
