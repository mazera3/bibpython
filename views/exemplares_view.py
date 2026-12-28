# views/exemplares_view.py
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QSpinBox,
    QDialogButtonBox,
    QLineEdit,
    QComboBox,
)
import unicodedata
from repositories.exemplar_repository import ExemplarRepository
from services.exemplar_service import ExemplarService
from utils.dialogo_overlay import DialogoOverlay


def normalizar_texto(texto):

    texto = str(texto or "").casefold()

    texto = unicodedata.normalize("NFD", texto)

    return "".join(c for c in texto if unicodedata.category(c) != "Mn")


class ExemplaresView(QWidget):

    voltar_solicitado = Signal()

    def __init__(self, parent=None):

        super().__init__(parent)

        self.repository = ExemplarRepository()
        self.service = ExemplarService()

        self.livro = None

        # Paginação
        self.pagina_atual = 0
        self.itens_por_pagina = 20
        self.total_exemplares = 0
        self.total_paginas = 1

        # Layout principal
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        # --------------------------------------------------
        # CABEÇALHO
        # --------------------------------------------------

        titulo = QLabel("Gerenciamento de Exemplares")
        titulo.setObjectName("tituloExemplares")

        layout.addWidget(titulo)

        self.label_livro = QLabel("Nenhum livro selecionado")
        self.label_livro.setObjectName("labelLivroExemplar")

        layout.addWidget(self.label_livro)

        # --------------------------------------------------
        # ESTATÍSTICAS
        # --------------------------------------------------

        layout_estatisticas = QHBoxLayout()

        self.label_total = QLabel("Total: 0")
        self.label_disponiveis = QLabel("Disponíveis: 0")
        self.label_emprestados = QLabel("Emprestados: 0")
        self.label_danificados = QLabel("Danificados: 0")

        for label in (
            self.label_total,
            self.label_disponiveis,
            self.label_emprestados,
            self.label_danificados,
        ):

            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            label.setObjectName("estatisticaExemplar")

            layout_estatisticas.addWidget(label)

        layout.addLayout(layout_estatisticas)

        # --------------------------------------------------
        # BARRA DE FERRAMENTAS
        # --------------------------------------------------

        barra = QHBoxLayout()
        # Pesquisa
        self.campo_pesquisa = QLineEdit()
        self.campo_pesquisa.setObjectName("campoPesquisa")
        self.campo_pesquisa.setPlaceholderText("Pesquisar por tombo ou livro...")

        self.campo_pesquisa.textChanged.connect(
            lambda: self.filtrar_exemplares(reiniciar_pagina=True)
        )
        # ******* BOTÕES *********

        self.btn_adicionar = QPushButton("Adicionar exemplares")
        self.btn_adicionar.setObjectName("btnAdicionarExemplares")
        self.btn_adicionar.clicked.connect(self.adicionar_exemplares)

        self.btn_editar = QPushButton("Editar tombo")
        self.btn_editar.setObjectName("btnEditarExemplar")
        self.btn_editar.clicked.connect(self.editar_tombo)

        self.btn_atualizar = QPushButton("Atualizar")
        self.btn_atualizar.setObjectName("btnAtualizarExemplares")
        self.btn_atualizar.clicked.connect(self.atualizar_tela)

        self.btn_excluir = QPushButton("Excluir exemplar")
        self.btn_excluir.setObjectName("btnExcluir")
        self.btn_excluir.clicked.connect(self.excluir_exemplar)

        self.btn_voltar = QPushButton("Voltar para Livros")
        self.btn_voltar.setObjectName("btnVoltar")
        self.btn_voltar.clicked.connect(self.voltar_solicitado.emit)

        barra.addWidget(self.btn_voltar)
        barra.addWidget(self.campo_pesquisa)
        barra.addWidget(self.btn_adicionar)
        barra.addWidget(self.btn_editar)
        barra.addWidget(self.btn_atualizar)
        barra.addWidget(self.btn_excluir)

        layout.addLayout(barra)

        # --------------------------------------------------
        # TABELA DE EXEMPLARES
        # --------------------------------------------------

        self.tabela = QTableWidget()

        self.tabela.setColumnCount(4)

        self.tabela.setHorizontalHeaderLabels(
            [
                "ID",
                "Tombo",
                "Livro",
                "Status",
            ]
        )

        self.tabela.setAlternatingRowColors(True)

        self.tabela.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)

        self.tabela.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)

        self.tabela.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)

        self.tabela.verticalHeader().setVisible(False)

        cabecalho = self.tabela.horizontalHeader()

        cabecalho.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        cabecalho.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)

        layout.addWidget(self.tabela, stretch=1)

        # Barra de paginação
        barra_paginacao = QHBoxLayout()

        self.btn_primeira = QPushButton("<<")
        self.btn_anterior = QPushButton("<")

        self.label_paginacao = QLabel("Página 1 de 1")
        self.label_paginacao.setObjectName("labelPaginacaoExemplares")

        self.btn_proxima = QPushButton(">")
        self.btn_ultima = QPushButton(">>")

        self.combo_itens_pagina = QComboBox()
        self.combo_itens_pagina.addItems(["20", "25", "50", "75", "100"])
        self.combo_itens_pagina.setCurrentText("20")

        barra_paginacao.addWidget(self.btn_primeira)
        barra_paginacao.addWidget(self.btn_anterior)
        barra_paginacao.addWidget(self.label_paginacao)
        barra_paginacao.addWidget(self.btn_proxima)
        barra_paginacao.addWidget(self.btn_ultima)
        barra_paginacao.addSpacing(10)
        barra_paginacao.addWidget(QLabel("Itens por página:"))
        barra_paginacao.addWidget(self.combo_itens_pagina)

        barra_paginacao.addStretch()

        layout.addLayout(barra_paginacao)

        # Eventos da paginação
        self.btn_primeira.clicked.connect(self.ir_primeira_pagina)
        self.btn_anterior.clicked.connect(self.ir_pagina_anterior)
        self.btn_proxima.clicked.connect(self.ir_proxima_pagina)
        self.btn_ultima.clicked.connect(self.ir_ultima_pagina)

        self.combo_itens_pagina.currentTextChanged.connect(
            self.alterar_itens_por_pagina
        )

    # Métodos de navegação
    def ir_primeira_pagina(self):
        self.pagina_atual = 0
        self.filtrar_exemplares()

    def ir_pagina_anterior(self):
        if self.pagina_atual > 0:
            self.pagina_atual -= 1
            self.filtrar_exemplares()

    def ir_proxima_pagina(self):
        if self.pagina_atual < self.total_paginas - 1:
            self.pagina_atual += 1
            self.filtrar_exemplares()

    def ir_ultima_pagina(self):
        self.pagina_atual = self.total_paginas - 1
        self.filtrar_exemplares()

    def alterar_itens_por_pagina(self, valor):
        self.itens_por_pagina = int(valor)
        self.pagina_atual = 0
        self.filtrar_exemplares()

    # --------------------------------------------------
    # RECEBER LIVRO SELECIONADO
    # --------------------------------------------------

    def carregar_livro(self, livro):

        self.btn_voltar.setVisible(True)

        self.livro = livro

        self.campo_pesquisa.clear()

        self.label_livro.setText(
            f"Livro: {livro.titulo} | " f"Código de localização: {livro.codigo}"
        )

        self.carregar_exemplares()

    # --------------------------------------------------
    # CARREGAR EXEMPLARES
    # --------------------------------------------------

    def carregar_exemplares(self):

        self.btn_adicionar.setVisible(self.livro is not None)

        self.btn_voltar.setVisible(self.livro is not None)

        self.btn_editar.setVisible(self.livro is None)

        if self.livro is None:

            exemplares = self.repository.listar()

            self.label_livro.setText("Todos os exemplares cadastrados")

            self.label_total.setText(f"Total: {len(exemplares)}")

            self.label_disponiveis.setText(
                f"Disponíveis: {sum(e['status'] == 'Disponível' for e in exemplares)}"
            )

            self.label_emprestados.setText(
                f"Emprestados: {sum(e['status'] in ('Emprestado', 'Atrasado') for e in exemplares)}"
            )

            self.label_danificados.setText(
                f"Danificados: {sum(e['status'] == 'Danificado' for e in exemplares)}"
            )

        else:

            exemplares = self.repository.listar_por_livro(self.livro.id)

            self.atualizar_estatisticas()

        self.exemplares = exemplares

        self.filtrar_exemplares()

    # --------------------------------------------------
    # ATUALIZAR ESTATÍSTICAS
    # --------------------------------------------------

    def atualizar_estatisticas(self):

        if self.livro is None:
            return

        dados = self.repository.contar_por_livro(self.livro.id)

        self.label_total.setText(f"Total: {dados['total']}")

        self.label_disponiveis.setText(f"Disponíveis: {dados['disponiveis']}")

        self.label_emprestados.setText(f"Emprestados: {dados['emprestados']}")

        self.label_danificados.setText(f"Danificados: {dados['danificados']}")

    # --------------------------------------------------
    # ADICIONAR EXEMPLARES
    # --------------------------------------------------

    def adicionar_exemplares(self):

        if self.livro is None:
            return

        dialogo = DialogoOverlay(self)

        dialogo.setWindowTitle("Adicionar exemplares")
        dialogo.setDialogWidth(400)

        mensagem = QLabel(
            f"Livro: {self.livro.titulo}\n\n" "Informe a quantidade de exemplares:"
        )

        mensagem.setWordWrap(True)

        dialogo.conteudo_layout.addWidget(mensagem)

        quantidade = QSpinBox()
        quantidade.setMinimum(1)
        quantidade.setMaximum(9999)
        quantidade.setValue(1)

        dialogo.conteudo_layout.addWidget(quantidade)

        botoes = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )

        botoes.accepted.connect(dialogo.accept)
        botoes.rejected.connect(dialogo.reject)

        dialogo.conteudo_layout.addWidget(botoes)

        if dialogo.exec() != DialogoOverlay.Accepted:
            return

        try:

            exemplares = self.service.adicionar_exemplares(
                self.livro.id, quantidade.value()
            )

            self.carregar_exemplares()

            tombos = ", ".join(exemplar.tombo for exemplar in exemplares)

            self.mostrar_sucesso(
                f"{len(exemplares)} exemplar(es) cadastrado(s).\n\n" f"Tombos: {tombos}"
            )

        except ValueError as erro:

            self.mostrar_aviso(str(erro))

        except Exception as erro:

            self.mostrar_aviso(f"Não foi possível cadastrar os exemplares.\n\n{erro}")

    # --------------------------------------------------
    # MENSAGENS
    # --------------------------------------------------

    def mostrar_sucesso(self, texto):

        dialogo = DialogoOverlay(self)

        dialogo.setWindowTitle("Operação concluída")
        dialogo.setDialogWidth(430)

        mensagem = QLabel("✔  " + texto)
        mensagem.setWordWrap(True)

        mensagem.setStyleSheet("""
            font-size: 14px;
            padding: 10px;
        """)

        dialogo.conteudo_layout.addWidget(mensagem)

        botoes = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok)

        botoes.accepted.connect(dialogo.accept)

        dialogo.conteudo_layout.addWidget(botoes)

        dialogo.exec()

    def mostrar_aviso(self, texto):

        dialogo = DialogoOverlay(self)

        dialogo.setWindowTitle("Atenção")
        dialogo.setDialogWidth(430)

        mensagem = QLabel("⚠  " + texto)
        mensagem.setWordWrap(True)

        mensagem.setStyleSheet("""
            font-size: 14px;
            padding: 10px;
        """)

        dialogo.conteudo_layout.addWidget(mensagem)

        botoes = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok)

        botoes.accepted.connect(dialogo.accept)

        dialogo.conteudo_layout.addWidget(botoes)

        dialogo.exec()

    # --------------------------------------------------
    # EXCLUIR EXEMPLAR
    # --------------------------------------------------

    def excluir_exemplar(self):

        linha = self.tabela.currentRow()

        if linha < 0:
            self.mostrar_aviso("Selecione um exemplar para excluir.")
            return

        exemplar_id = int(self.tabela.item(linha, 0).text())

        tombo = self.tabela.item(linha, 1).text()

        status = self.tabela.item(linha, 3).text()

        if status == "Emprestado":
            self.mostrar_aviso("Este exemplar está emprestado e não pode ser excluído.")
            return

        dialogo = DialogoOverlay(self)

        dialogo.setWindowTitle("Confirmar exclusão")
        dialogo.setDialogWidth(400)

        mensagem = QLabel(f"Deseja realmente excluir o exemplar:\n\n{tombo}?")

        mensagem.setWordWrap(True)
        mensagem.setAlignment(Qt.AlignmentFlag.AlignCenter)

        dialogo.conteudo_layout.addWidget(mensagem)

        botoes = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Yes | QDialogButtonBox.StandardButton.No
        )

        botoes.button(QDialogButtonBox.StandardButton.Yes).clicked.connect(
            dialogo.accept
        )

        botoes.button(QDialogButtonBox.StandardButton.No).clicked.connect(
            dialogo.reject
        )

        dialogo.conteudo_layout.addWidget(botoes)

        if dialogo.exec() != DialogoOverlay.Accepted:
            return

        resultado = self.repository.excluir(exemplar_id)

        if resultado:

            self.carregar_exemplares()

            self.mostrar_sucesso(f"Exemplar {tombo} excluído com sucesso!")

        else:

            self.mostrar_aviso(
                "Não foi possível excluir o exemplar. "
                "Verifique se ele está emprestado."
            )

    def filtrar_exemplares(self, reiniciar_pagina=False):

        if reiniciar_pagina:
            self.pagina_atual = 0

        # pesquisa = self.campo_pesquisa.text().strip().lower()
        pesquisa = normalizar_texto(self.campo_pesquisa.text().strip())

        # Filtragem dos exemplares
        if self.livro is None:
            filtrados = [
                e
                for e in self.exemplares
                # if pesquisa in str(e["tombo"]).lower()
                # or pesquisa in str(e["livro_titulo"]).lower()
                if pesquisa in normalizar_texto(e["tombo"])
                or pesquisa in normalizar_texto(e["livro_titulo"])
            ]
        else:
            filtrados = [
                e
                for e in self.exemplares
                # if pesquisa in str(e.tombo).lower()
                # or pesquisa in str(e.livro_titulo).lower()
                if pesquisa in normalizar_texto(e.tombo)
                or pesquisa in normalizar_texto(e.livro_titulo)
            ]

        # Calcular paginação
        self.total_exemplares = len(filtrados)

        self.total_paginas = max(
            1,
            (self.total_exemplares + self.itens_por_pagina - 1)
            // self.itens_por_pagina,
        )

        # Garantir que a página atual continue válida
        if self.pagina_atual >= self.total_paginas:
            self.pagina_atual = self.total_paginas - 1

        deslocamento = self.pagina_atual * self.itens_por_pagina

        pagina = filtrados[deslocamento : deslocamento + self.itens_por_pagina]

        # Atualizar tabela
        self.tabela.setRowCount(len(pagina))

        for linha, exemplar in enumerate(pagina):

            if self.livro is None:
                valores = [
                    exemplar["id"],
                    exemplar["tombo"],
                    exemplar["livro_titulo"],
                    exemplar["status"],
                ]
            else:
                valores = [
                    exemplar.id,
                    exemplar.tombo,
                    exemplar.livro_titulo,
                    exemplar.status,
                ]

            for coluna, valor in enumerate(valores):

                item = QTableWidgetItem(str(valor))

                if coluna in (0, 1, 3):
                    item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

                # Cores do status
                if coluna == 3:

                    if valor == "Disponível":
                        item.setForeground(QColor("#2563EB"))

                    elif valor == "Emprestado":
                        item.setForeground(QColor("#EA580C"))

                    elif valor == "Atrasado":
                        item.setForeground(QColor("#DC2626"))

                self.tabela.setItem(linha, coluna, item)

        # Atualizar informações da paginação
        self.label_paginacao.setText(
            f"Página {self.pagina_atual + 1} de {self.total_paginas}"
            f" | Total: {self.total_exemplares}"
        )

        # Habilitar ou desabilitar botões
        self.btn_primeira.setEnabled(self.pagina_atual > 0)
        self.btn_anterior.setEnabled(self.pagina_atual > 0)

        self.btn_proxima.setEnabled(self.pagina_atual < self.total_paginas - 1)

        self.btn_ultima.setEnabled(self.pagina_atual < self.total_paginas - 1)

    # Limpar Tela
    def atualizar_tela(self):

        self.campo_pesquisa.clear()

        self.carregar_exemplares()

    # Editar Tombo
    def editar_tombo(self):

        linha = self.tabela.currentRow()

        if linha < 0:
            self.mostrar_aviso("Selecione um exemplar para editar.")
            return

        exemplar_id = int(self.tabela.item(linha, 0).text())
        tombo_atual = self.tabela.item(linha, 1).text()

        dialogo = DialogoOverlay(self)

        dialogo.setWindowTitle("Editar tombo")
        dialogo.setDialogWidth(400)

        mensagem = QLabel("Informe o novo número de tombo:")
        mensagem.setAlignment(Qt.AlignmentFlag.AlignCenter)

        campo_tombo = QLineEdit()
        campo_tombo.setText(tombo_atual)
        campo_tombo.selectAll()
        campo_tombo.setPlaceholderText("Digite o novo tombo")

        dialogo.conteudo_layout.addWidget(mensagem)
        dialogo.conteudo_layout.addWidget(campo_tombo)

        botoes = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )

        botoes.button(QDialogButtonBox.StandardButton.Save).clicked.connect(
            dialogo.accept
        )

        botoes.button(QDialogButtonBox.StandardButton.Cancel).clicked.connect(
            dialogo.reject
        )

        dialogo.conteudo_layout.addWidget(botoes)

        campo_tombo.setFocus()

        if dialogo.exec() != DialogoOverlay.Accepted:
            return

        novo_tombo = campo_tombo.text().strip()

        if not novo_tombo:
            self.mostrar_aviso("Informe um número de tombo.")
            return

        if novo_tombo == tombo_atual:
            return

        resultado = self.repository.atualizar_tombo(
            exemplar_id,
            novo_tombo,
        )

        if resultado:

            self.carregar_exemplares()

            self.mostrar_sucesso(f"Tombo alterado de {tombo_atual} para {novo_tombo}!")

        else:

            self.mostrar_aviso(
                f"O tombo {novo_tombo} já está cadastrado em outro exemplar."
            )
