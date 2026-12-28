from PySide6.QtWidgets import (
    QFormLayout,
    QLineEdit,
    QComboBox,
    QDialogButtonBox,
    QPlainTextEdit,
    QLabel,
    QSizePolicy,
    QCompleter,
)

from PySide6.QtCore import Qt

from models.livro import Livro

from repositories.autor_repository import AutorRepository
from repositories.editora_repository import EditoraRepository
from repositories.genero_repository import GeneroRepository
from repositories.tipo_repository import TipoRepository
from utils.dialogo_overlay import DialogoOverlay


class FormularioLivro(DialogoOverlay):

    def __init__(self, livro=None, parent=None):

        super().__init__(parent)

        self.livro_original = livro

        self.autor_repository = AutorRepository()
        self.editora_repository = EditoraRepository()
        self.genero_repository = GeneroRepository()
        self.tipo_repository = TipoRepository()

        self.setWindowTitle("Editar Livro" if livro else "Cadastro de Livro")
        self.setDialogWidth(560)

        layout = self.conteudo_layout

        formulario = QFormLayout()
        formulario.setSpacing(10)

        self.campo_titulo = QLineEdit()
        self.campo_codigo = QLineEdit()

        self.combo_autor = QComboBox()
        self.combo_editora = QComboBox()
        self.combo_genero = QComboBox()
        self.combo_tipo = QComboBox()

        self.campo_isbn = QLineEdit()
        self.campo_ano = QLineEdit()

        # Campo Sinopse
        self.campo_sinopse = QPlainTextEdit()
        self.campo_sinopse.setPlaceholderText("Digite a sinopse do livro...")
        self.campo_sinopse.setMinimumHeight(70)
        self.campo_sinopse.setMaximumHeight(70)

        self.campo_sinopse.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed
        )

        # Carregar autores
        for autor in self.autor_repository.listar():
            self.combo_autor.addItem(autor.nome, autor.id)

        self.combo_autor.setPlaceholderText("Digite o nome do autor...")

        # Carregar editoras
        for editora in self.editora_repository.listar():
            self.combo_editora.addItem(editora.nome, editora.id)

        self.combo_editora.setPlaceholderText("Digite o nome da editora...")

        # Carregar gêneros
        for genero in self.genero_repository.listar():
            self.combo_genero.addItem(genero.nome, genero.id)

        self.combo_genero.setPlaceholderText("Digite o gênero...")

        # Carregar tipos
        for tipo in self.tipo_repository.listar():
            self.combo_tipo.addItem(tipo.nome, tipo.id)

        self.combo_tipo.setPlaceholderText("Digite o tipo...")

        # Habilitar pesquisa nos relacionamentos
        self.configurar_pesquisa(self.combo_autor)
        self.configurar_pesquisa(self.combo_editora)
        self.configurar_pesquisa(self.combo_genero)
        self.configurar_pesquisa(self.combo_tipo)

        # Campos do formulário
        formulario.addRow("Título:", self.campo_titulo)
        formulario.addRow("Código (estante/prateleira):", self.campo_codigo)
        formulario.addRow("Autor:", self.combo_autor)
        formulario.addRow("Editora:", self.combo_editora)
        formulario.addRow("Gênero:", self.combo_genero)
        formulario.addRow("Tipo:", self.combo_tipo)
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

            indice_genero = self.combo_genero.findData(livro.id_genero)

            if indice_genero >= 0:
                self.combo_genero.setCurrentIndex(indice_genero)

            indice_tipo = self.combo_tipo.findData(livro.id_tipo)

            if indice_tipo >= 0:
                self.combo_tipo.setCurrentIndex(indice_tipo)

        # Botões
        botoes = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )

        botoes.accepted.connect(self.salvar)
        botoes.rejected.connect(self.reject)

        layout.addWidget(botoes)

    # --------------------------------------------------
    # Mensagens
    # --------------------------------------------------

    def mostrar_aviso(self, texto):

        dialogo = DialogoOverlay(self)

        dialogo.setWindowTitle("Atenção")
        dialogo.setDialogWidth(380)

        mensagem = QLabel(texto)
        mensagem.setWordWrap(True)

        dialogo.conteudo_layout.addWidget(mensagem)

        botoes = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok)
        botoes.accepted.connect(dialogo.accept)

        dialogo.conteudo_layout.addWidget(botoes)

        dialogo.exec()

    # --------------------------------------------------
    # Salvar
    # --------------------------------------------------

    def salvar(self):

        titulo = self.campo_titulo.text().strip()
        codigo = self.campo_codigo.text().strip().upper()

        id_autor = self.combo_autor.currentData()
        id_editora = self.combo_editora.currentData()
        id_genero = self.combo_genero.currentData()
        id_tipo = self.combo_tipo.currentData()

        # Validar se o texto digitado corresponde a um item existente
        if self.combo_autor.currentIndex() < 0:
            id_autor = None

        if self.combo_editora.currentIndex() < 0:
            id_editora = None

        if self.combo_genero.currentIndex() < 0:
            id_genero = None

        if self.combo_tipo.currentIndex() < 0:
            id_tipo = None
            #

        if not titulo:

            self.mostrar_aviso("Informe o título do livro.")
            self.campo_titulo.setFocus()
            return

        if not codigo:

            self.mostrar_aviso("Informe o código da estante/prateleira.")
            self.campo_codigo.setFocus()
            return

        if id_autor is None:

            self.mostrar_aviso("Selecione o autor do livro.")
            self.combo_autor.setFocus()
            return

        id_livro = self.livro_original.id if self.livro_original else None

        status_atual = (
            self.livro_original.status if self.livro_original else "Disponível"
        )

        sinopse = self.campo_sinopse.toPlainText().strip()

        self.livro = Livro(
            id=id_livro,
            titulo=titulo,
            id_autor=id_autor,
            id_editora=id_editora,
            id_genero=id_genero,
            id_tipo=id_tipo,
            isbn=self.campo_isbn.text().strip(),
            ano=self.campo_ano.text().strip(),
            codigo=codigo,
            sinopse=sinopse,
            status=status_atual,
        )

        self.accept()

    # --------------------------------------------------
    # Pesquisa nos relacionamentos
    # --------------------------------------------------

    def configurar_pesquisa(self, combo):

        combo.setEditable(True)

        combo.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)

        completer = QCompleter(combo.model(), combo)

        completer.setCompletionMode(QCompleter.CompletionMode.PopupCompletion)

        completer.setFilterMode(Qt.MatchFlag.MatchContains)

        completer.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)

        combo.setCompleter(completer)

        combo.setCurrentIndex(-1)
