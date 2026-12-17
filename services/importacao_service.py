import csv
from pathlib import Path

from openpyxl import load_workbook
from odf.opendocument import load
from odf.table import Table, TableRow, TableCell
from odf.text import P


class ImportacaoService:

    def ler_arquivo(self, caminho):

        caminho = Path(caminho)
        extensao = caminho.suffix.lower()

        if extensao == ".xlsx":
            return self._ler_excel(caminho)

        elif extensao == ".ods":
            return self._ler_ods(caminho)

        elif extensao == ".csv":
            return self._ler_csv(caminho)

        else:
            raise ValueError("Formato de arquivo não suportado.")

    # Ler Excel
    def _ler_excel(self, caminho):

        arquivo = load_workbook(caminho, read_only=True, data_only=True)

        dados = {}

        try:

            for planilha in arquivo.worksheets:

                linhas = planilha.iter_rows(values_only=True)

                # Primeira linha contém os cabeçalhos
                cabecalhos = next(linhas, None)

                if not cabecalhos:
                    continue

                cabecalhos = [
                    str(coluna).strip().lower() if coluna is not None else ""
                    for coluna in cabecalhos
                ]

                registros = []

                for linha in linhas:

                    # Ignora linhas completamente vazias
                    if not any(valor is not None for valor in linha):
                        continue

                    registro = dict(zip(cabecalhos, linha))

                    registros.append(registro)

                dados[planilha.title.strip().lower()] = registros

        finally:
            arquivo.close()

        return dados

    # Ler ODS
    def _ler_ods(self, caminho):

        arquivo = load(caminho)

        dados = {}

        for planilha in arquivo.spreadsheet.getElementsByType(Table):

            nome = planilha.getAttribute("name").strip().lower()

            linhas = []

            for linha in planilha.getElementsByType(TableRow):

                valores = []

                for celula in linha.getElementsByType(TableCell):

                    repeticoes = celula.getAttribute("numbercolumnsrepeated")

                    repeticoes = int(repeticoes or 1)

                    paragrafos = celula.getElementsByType(P)

                    texto = " ".join(
                        "".join(
                            str(item) if isinstance(item, str) else ""
                            for item in paragrafo.childNodes
                        )
                        for paragrafo in paragrafos
                    ).strip()

                    valor = texto if texto else None

                    valores.extend([valor] * repeticoes)

                # Ignora linhas completamente vazias
                if any(valor is not None for valor in valores):
                    linhas.append(valores)

            if not linhas:
                continue

            cabecalhos = [
                str(coluna).strip().lower() if coluna is not None else ""
                for coluna in linhas[0]
            ]

            registros = []

            for linha in linhas[1:]:

                registro = dict(zip(cabecalhos, linha))

                registros.append(registro)

            dados[nome] = registros

        return dados
