# views/importacao_view.py
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QFileDialog,
    QComboBox,
    QGroupBox,
    QScrollArea,
    QDialogButtonBox,
    QApplication,
    QMessageBox,
)
from utils.dialogo_overlay import DialogoOverlay
from services.importacao_service import ImportacaoService
from datetime import datetime


class ImportacaoView(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.arquivos = {
            "xlsx": None,
            "ods": None,
            "autores": None,
            "editoras": None,
            "generos": None,
            "tipos": None,
            "leitores": None,
            "livros": None,
            "exemplares": None,
        }
        self.etiquetas = {}
        self.criar_interface()

    def criar_interface(self):

        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        # Título
        titulo = QLabel("📥 Importação de Dados")
        titulo.setObjectName("tituloImportacao")

        layout.addWidget(titulo)

        descricao = QLabel(
            "Importe livros, exemplares, autores, editoras, "
            "gêneros, tipos e leitores a partir de planilhas "
            "ou arquivos CSV."
        )
        descricao.setObjectName("descricaoImportacao")
        descricao.setWordWrap(True)

        layout.addWidget(descricao)

        # Formato
        grupo_formato = QGroupBox("Formato dos arquivos")
        grupo_formato.setObjectName("grupoImportacao")

        layout_formato = QVBoxLayout(grupo_formato)

        self.combo_formato = QComboBox()

        self.combo_formato.addItems(
            [
                "Excel (.xlsx)",
                "LibreOffice Calc (.ods)",
                "Arquivos CSV (.csv)",
            ]
        )

        self.combo_formato.currentIndexChanged.connect(self.alterar_formato)

        layout_formato.addWidget(self.combo_formato)

        layout.addWidget(grupo_formato)

        # Área de seleção
        self.area_arquivos = QGroupBox("Selecionar arquivos")
        self.area_arquivos.setObjectName("grupoImportacao")
        self.area_arquivos.setMaximumWidth(500)

        self.layout_arquivos = QVBoxLayout(self.area_arquivos)

        layout.addWidget(self.area_arquivos)

        # Resultado
        self.resultado = QLabel("Nenhuma importação realizada.")
        self.resultado.setObjectName("resultadoImportacao")

        self.resultado.setWordWrap(True)

        self.resultado.setAlignment(
            Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft
        )

        layout.addWidget(self.resultado)

        # Botões
        linha_botoes = QHBoxLayout()

        self.btn_importar = QPushButton("Importar Dados")
        self.btn_importar.setObjectName("btnImportarDados")
        self.btn_importar.setFixedWidth(150)
        self.btn_importar.setEnabled(False)
        self.btn_importar.clicked.connect(self.executar_importacao)

        linha_botoes.addWidget(self.btn_importar)
        linha_botoes.addStretch()

        layout.addLayout(linha_botoes)

        self.alterar_formato()

    # --------------------------------------------------
    # FORMATO
    # --------------------------------------------------

    def alterar_formato(self):

        while self.layout_arquivos.count():

            item = self.layout_arquivos.takeAt(0)

            widget = item.widget()

            if widget:
                widget.deleteLater()

            elif item.layout():
                self.limpar_layout(item.layout())

        # Descarta referências às etiquetas antigas
        self.etiquetas.clear()

        formato = self.combo_formato.currentIndex()

        if formato == 0:
            self.selecionar_planilha("xlsx")

        elif formato == 1:
            self.selecionar_planilha("ods")

        else:
            self.selecionar_csv()

        self.atualizar_botao()

    def limpar_layout(self, layout):

        while layout.count():

            item = layout.takeAt(0)

            if item.widget():
                item.widget().deleteLater()

            elif item.layout():
                self.limpar_layout(item.layout())

    # --------------------------------------------------
    # EXCEL E ODS
    # --------------------------------------------------

    def selecionar_planilha(self, formato):

        botao = QPushButton("Selecionar arquivo")
        botao.setFixedWidth(150)

        etiqueta = QLabel("Nenhum arquivo selecionado.")

        botao.clicked.connect(lambda: self.escolher_planilha(formato, etiqueta))

        self.layout_arquivos.addWidget(botao, 0, Qt.AlignmentFlag.AlignLeft)
        self.layout_arquivos.addWidget(etiqueta)

        self.etiquetas[formato] = etiqueta

    def escolher_planilha(self, formato, etiqueta):

        filtro = (
            "Planilhas Excel (*.xlsx)"
            if formato == "xlsx"
            else "Planilhas LibreOffice (*.ods)"
        )

        caminho, _ = QFileDialog.getOpenFileName(
            self,
            "Selecionar planilha",
            "",
            filtro,
        )

        if caminho:
            self.arquivos[formato] = caminho
            etiqueta.setText(Path(caminho).name)

        self.atualizar_botao()

    # --------------------------------------------------
    # CSV
    # --------------------------------------------------

    def selecionar_csv(self):

        entidades = [
            ("autores", "1. AUTORES"),
            ("editoras", "2. EDITORAS"),
            ("generos", "3. GÊNEROS"),
            ("tipos", "4. TIPOS"),
            ("leitores", "5. LEITORES"),
            ("livros", "6. LIVROS"),
            ("exemplares", "7. EXEMPLARES"),
        ]

        self.etiquetas.clear()

        for chave, nome in entidades:

            linha = QHBoxLayout()

            etiqueta = QLabel(f"{nome}: nenhum arquivo selecionado.")

            botao = QPushButton("Selecionar")

            botao.clicked.connect(
                lambda checked=False, c=chave, e=etiqueta: self.escolher_csv(c, e)
            )

            linha.addWidget(etiqueta, 1)
            linha.addWidget(botao)

            self.layout_arquivos.addLayout(linha)

            self.etiquetas[chave] = etiqueta

    def escolher_csv(self, entidade, etiqueta):

        caminho, _ = QFileDialog.getOpenFileName(
            self,
            f"Selecionar CSV de {entidade}",
            "",
            "Arquivos CSV (*.csv)",
        )

        if caminho:
            self.arquivos[entidade] = caminho
            etiqueta.setText(f"{entidade.capitalize()}: {Path(caminho).name}")

        self.atualizar_botao()

    # --------------------------------------------------
    # BOTÃO IMPORTAR
    # --------------------------------------------------

    def atualizar_botao(self):

        formato = self.combo_formato.currentIndex()

        if formato == 0:
            habilitado = bool(self.arquivos["xlsx"])

        elif formato == 1:
            habilitado = bool(self.arquivos["ods"])

        else:
            habilitado = any(
                self.arquivos.get(entidade)
                for entidade in (
                    "autores",
                    "editoras",
                    "generos",
                    "tipos",
                    "leitores",
                    "livros",
                )
            )

        self.btn_importar.setEnabled(habilitado)

        # --------------------------------------------------

    # --------------------------------------------------
    # EXECUTAR IMPORTAÇÃO
    # --------------------------------------------------

    def executar_importacao(self):

        formato = self.combo_formato.currentIndex()

        service = ImportacaoService()

        resultado_final = {
            "importados": {
                "autores": 0,
                "editoras": 0,
                "generos": 0,
                "tipos": 0,
                "leitores": 0,
                "livros": 0,
                "exemplares": 0,
            },
            "duplicados": {
                "autores": 0,
                "editoras": 0,
                "generos": 0,
                "tipos": 0,
                "leitores": 0,
                "livros": 0,
                "exemplares": 0,
            },
            "erros": [],
        }

        arquivos_para_importar = []

        if formato == 0:
            arquivos_para_importar.append((self.arquivos["xlsx"], None))

        elif formato == 1:
            arquivos_para_importar.append((self.arquivos["ods"], None))

        else:
            for entidade in (
                "autores",
                "editoras",
                "generos",
                "tipos",
                "leitores",
                "livros",
                "exemplares",
            ):
                caminho = self.arquivos.get(entidade)

                if caminho:
                    nome_arquivo = Path(caminho).stem.lower()

                    if nome_arquivo != entidade:
                        dialogo = DialogoOverlay(self)

                        dialogo.setWindowTitle("Nome de arquivo inválido")
                        dialogo.setDialogWidth(400)

                        mensagem = QLabel(
                            f"O arquivo selecionado para {entidade.capitalize()} "
                            f"deve se chamar {entidade}.csv."
                        )

                        mensagem.setWordWrap(True)

                        dialogo.conteudo_layout.addWidget(mensagem)

                        botoes = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok)
                        botoes.accepted.connect(dialogo.accept)

                        dialogo.conteudo_layout.addWidget(botoes)

                        dialogo.exec()

                        return

                    arquivos_para_importar.append((caminho, entidade))

        self.btn_importar.setEnabled(False)

        try:

            for caminho, entidade in arquivos_para_importar:

                try:
                    resultado = service.importar(caminho, entidade)

                    for chave, quantidade in resultado["importados"].items():
                        resultado_final["importados"][chave] += quantidade

                    for chave, quantidade in resultado["duplicados"].items():
                        resultado_final["duplicados"][chave] += quantidade

                    resultado_final["erros"].extend(resultado["erros"])

                except Exception as erro:
                    resultado_final["erros"].append(
                        f"Arquivo {Path(caminho).name}: {erro}"
                    )

        finally:
            self.btn_importar.setEnabled(True)

        # Totais
        total_importados = sum(resultado_final["importados"].values())
        total_duplicados = sum(resultado_final["duplicados"].values())
        total_erros = len(resultado_final["erros"])

        # --------------------------------------------------
        # MONTAGEM DO RELATÓRIO COMPLETO
        # --------------------------------------------------

        texto_relatorio = (
            "# RESULTADO DA IMPORTAÇÃO\n\n"
            f"Importação concluída {'com avisos' if total_erros else 'com sucesso'}\n\n"
            "Resultado da importação\n\n"
            "# REGISTROS IMPORTADOS\n"
            f"Autores: {resultado_final['importados']['autores']}\n"
            f"Editoras: {resultado_final['importados']['editoras']}\n"
            f"Gêneros: {resultado_final['importados']['generos']}\n"
            f"Tipos: {resultado_final['importados']['tipos']}\n"
            f"Leitores: {resultado_final['importados']['leitores']}\n"
            f"Livros: {resultado_final['importados']['livros']}\n"
            f"Exemplares: {resultado_final['importados']['exemplares']}\n\n"
            f"Total importados: {total_importados}\n"
            f"Duplicados ignorados: {total_duplicados}\n"
            f"Erros: {total_erros}\n"
        )

        if resultado_final["erros"]:
            texto_relatorio += "\n# DETALHES DOS ERROS\n\n"

            texto_relatorio += "\n".join(
                f"- {erro}" for erro in resultado_final["erros"]
            )

        # Mensagem resumida na janela
        self.resultado.setText(
            f"Última importação: {total_importados} importados, "
            f"{total_duplicados} duplicados e {total_erros} erros."
        )

        # --------------------------------------------------
        # JANELA DE RESULTADO
        # --------------------------------------------------

        dialogo = DialogoOverlay(self)

        if total_erros:
            dialogo.setWindowTitle("Importação concluída com avisos")
        else:
            dialogo.setWindowTitle("Importação concluída")

        dialogo.setDialogWidth(550)

        titulo = QLabel("Resultado da importação")

        titulo.setStyleSheet("""
            font-size: 16px;
            font-weight: bold;
            color: #1f2937;
        """)

        dialogo.conteudo_layout.addWidget(titulo)

        # --------------------------------------------------
        # RESUMO
        # --------------------------------------------------

        resumo = QLabel(
            "REGISTROS IMPORTADOS\n"
            f"Autores: {resultado_final['importados']['autores']}\n"
            f"Editoras: {resultado_final['importados']['editoras']}\n"
            f"Gêneros: {resultado_final['importados']['generos']}\n"
            f"Tipos: {resultado_final['importados']['tipos']}\n"
            f"Leitores: {resultado_final['importados']['leitores']}\n"
            f"Livros: {resultado_final['importados']['livros']}\n"
            f"Exemplares: {resultado_final['importados']['exemplares']}\n"
            "\n"
            f"Total importados: {total_importados}\n"
            f"Duplicados ignorados: {total_duplicados}\n"
            f"Erros: {total_erros}"
        )

        resumo.setWordWrap(True)

        resumo.setStyleSheet("""
            font-size: 14px;
            padding: 8px;
        """)

        dialogo.conteudo_layout.addWidget(resumo)

        # --------------------------------------------------
        # DETALHES DOS ERROS
        # --------------------------------------------------

        if resultado_final["erros"]:

            titulo_erros = QLabel("Detalhes dos erros:")

            titulo_erros.setStyleSheet("""
                font-weight: bold;
                color: #dc2626;
            """)

            dialogo.conteudo_layout.addWidget(titulo_erros)

            detalhes = "\n\n".join(f"• {erro}" for erro in resultado_final["erros"])

            area_detalhes = QScrollArea()

            area_detalhes.setWidgetResizable(True)
            area_detalhes.setMaximumHeight(220)

            conteudo_detalhes = QLabel(detalhes)

            conteudo_detalhes.setWordWrap(True)
            conteudo_detalhes.setAlignment(
                Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft
            )

            area_detalhes.setWidget(conteudo_detalhes)

            dialogo.conteudo_layout.addWidget(area_detalhes)

        # --------------------------------------------------
        # COPIAR E SALVAR RELATÓRIO
        # --------------------------------------------------

        layout_acoes = QHBoxLayout()

        btn_copiar = QPushButton("Copiar relatório")
        btn_salvar = QPushButton("Salvar relatório")

        layout_acoes.addWidget(btn_copiar)
        layout_acoes.addWidget(btn_salvar)

        dialogo.conteudo_layout.addLayout(layout_acoes)

        # Mensagem de retorno
        status_relatorio = QLabel("")

        status_relatorio.setStyleSheet("""
            color: #16a34a;
            font-size: 12px;
        """)

        dialogo.conteudo_layout.addWidget(status_relatorio)

        # --------------------------------------------------
        # AÇÃO: COPIAR
        # --------------------------------------------------

        def copiar_relatorio():

            QApplication.clipboard().setText(texto_relatorio)

            status_relatorio.setText("Relatório copiado para a área de transferência!")

        btn_copiar.clicked.connect(copiar_relatorio)

        # --------------------------------------------------
        # AÇÃO: SALVAR
        # --------------------------------------------------

        def salvar_relatorio():

            nome_arquivo = (
                f"relatorio_importacao_"
                f"{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.txt"
            )

            caminho, _ = QFileDialog.getSaveFileName(
                dialogo,
                "Salvar relatório de importação",
                nome_arquivo,
                "Arquivo de texto (*.txt)",
            )

            if not caminho:
                return

            if not caminho.lower().endswith(".txt"):
                caminho += ".txt"

            try:

                with open(caminho, "w", encoding="utf-8") as arquivo:
                    arquivo.write(texto_relatorio)

                status_relatorio.setText("Relatório salvo com sucesso!")

            except OSError as erro:

                status_relatorio.setStyleSheet("""
                    color: #dc2626;
                    font-size: 12px;
                """)

                status_relatorio.setText(f"Erro ao salvar relatório: {erro}")

        btn_salvar.clicked.connect(salvar_relatorio)

        # --------------------------------------------------
        # BOTÃO OK
        # --------------------------------------------------

        botoes = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok)

        botoes.accepted.connect(dialogo.accept)

        dialogo.conteudo_layout.addWidget(botoes)

        dialogo.exec()

        self.limpar_selecao()

    # --------------------------------------------------
    # Limpar a tela
    # --------------------------------------------------

    def limpar_selecao(self):

        # Limpa os caminhos
        for chave in self.arquivos:
            self.arquivos[chave] = None

        # Se CSV estiver selecionado, reconstrói a interface
        if self.combo_formato.currentIndex() == 2:

            self.alterar_formato()

        else:

            self.alterar_formato()

        self.atualizar_botao()
