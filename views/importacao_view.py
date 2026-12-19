from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QFileDialog,
    QComboBox,
    QGroupBox,
    QMessageBox,
)

from services.importacao_service import ImportacaoService


class ImportacaoView(QDialog):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowFlags(
            self.windowFlags()
            | Qt.WindowType.WindowMinimizeButtonHint
            | Qt.WindowType.WindowMaximizeButtonHint
        )

        self.setSizeGripEnabled(True)

        self.setWindowTitle("Importação de Dados")
        self.setMinimumSize(750, 500)
        self.resize(850, 550)

        self.arquivos = {
            "xlsx": None,
            "ods": None,
            "livros": None,
            "autores": None,
            "editoras": None,
            "leitores": None,
        }

        self.criar_interface()

    def criar_interface(self):

        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        # Título
        titulo = QLabel("Importação de Dados")

        titulo.setStyleSheet("""
            font-size: 24px;
            font-weight: bold;
            padding: 10px;
        """)

        layout.addWidget(titulo)

        descricao = QLabel(
            "Importe livros, autores, editoras e leitores "
            "a partir de planilhas ou arquivos CSV."
        )

        descricao.setWordWrap(True)

        layout.addWidget(descricao)

        # Formato
        grupo_formato = QGroupBox("Formato dos arquivos")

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

        self.layout_arquivos = QVBoxLayout(self.area_arquivos)

        layout.addWidget(self.area_arquivos)

        # Resultado
        self.resultado = QLabel("Nenhuma importação realizada.")

        self.resultado.setWordWrap(True)

        self.resultado.setAlignment(
            Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft
        )

        layout.addWidget(self.resultado)

        # Botões
        linha_botoes = QHBoxLayout()

        linha_botoes.addStretch()

        self.btn_importar = QPushButton("Importar Dados")
        self.btn_importar.setEnabled(False)
        self.btn_importar.clicked.connect(self.executar_importacao)

        self.btn_fechar = QPushButton("Fechar")
        self.btn_fechar.clicked.connect(self.close)

        linha_botoes.addWidget(self.btn_importar)
        linha_botoes.addWidget(self.btn_fechar)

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

        extensao = "Excel (*.xlsx)" if formato == "xlsx" else "Calc (*.ods)"

        botao = QPushButton("Selecionar arquivo")

        etiqueta = QLabel("Nenhum arquivo selecionado.")

        botao.clicked.connect(lambda: self.escolher_planilha(formato, etiqueta))

        self.layout_arquivos.addWidget(botao)
        self.layout_arquivos.addWidget(etiqueta)

        self.arquivos[formato + "_label"] = etiqueta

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
            ("livros", "Livros"),
            ("autores", "Autores"),
            ("editoras", "Editoras"),
            ("leitores", "Leitores"),
        ]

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

            self.arquivos[chave + "_label"] = etiqueta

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
                self.arquivos[entidade]
                for entidade in ("livros", "autores", "editoras", "leitores")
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
                "leitores": 0,
                "livros": 0,
            },
            "duplicados": {
                "autores": 0,
                "editoras": 0,
                "leitores": 0,
                "livros": 0,
            },
            "erros": [],
        }

        arquivos_para_importar = []

        if formato == 0:
            arquivos_para_importar.append((self.arquivos["xlsx"], None))

        elif formato == 1:
            arquivos_para_importar.append((self.arquivos["ods"], None))

        else:
            for entidade in ("autores", "editoras", "leitores", "livros"):
                caminho = self.arquivos[entidade]

                if caminho:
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

        # Mensagem resumida na janela
        self.resultado.setText(
            f"Última importação: {total_importados} importados, "
            f"{total_duplicados} duplicados e {total_erros} erros."
        )

        # Resumo da importação
        mensagem = QMessageBox(self)

        if total_erros:
            mensagem.setIcon(QMessageBox.Icon.Warning)
            mensagem.setWindowTitle("Importação concluída com avisos")
        else:
            mensagem.setIcon(QMessageBox.Icon.Information)
            mensagem.setWindowTitle("Importação concluída")

        mensagem.setText("Resultado da importação")

        mensagem.setInformativeText(
            f"Importados: {total_importados}\n"
            f"Duplicados ignorados: {total_duplicados}\n"
            f"Erros: {total_erros}"
        )

        mensagem.setStyleSheet("""
            QMessageBox {
                min-width: 300px;
            }

            QLabel {
                min-width: 250px;
            }
        """)

        # Detalhes expansíveis
        if resultado_final["erros"]:

            detalhes = "\n".join(f"• {erro}" for erro in resultado_final["erros"])

            mensagem.setDetailedText(detalhes)

        mensagem.setStandardButtons(QMessageBox.StandardButton.Ok)

        mensagem.setMinimumWidth(550)

        mensagem.exec()
