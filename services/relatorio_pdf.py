# services/relatorio_pdf.py
from datetime import datetime, date
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)


class RelatorioPDF:

    @staticmethod
    def gerar(caminho, estatisticas, livros):

        documento = SimpleDocTemplate(
            caminho,
            pagesize=landscape(A4),
            rightMargin=15 * mm,
            leftMargin=15 * mm,
            topMargin=15 * mm,
            bottomMargin=15 * mm,
        )

        estilos = getSampleStyleSheet()

        estilo_titulo = ParagraphStyle(
            "TituloRelatorio",
            parent=estilos["Title"],
            fontSize=20,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#1E3A8A"),
            spaceAfter=8,
        )

        estilo_subtitulo = ParagraphStyle(
            "SubtituloRelatorio",
            parent=estilos["Normal"],
            fontSize=10,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#64748B"),
        )

        estilo_secao = ParagraphStyle(
            "SecaoRelatorio",
            parent=estilos["Heading2"],
            fontSize=13,
            textColor=colors.HexColor("#1E3A8A"),
            spaceBefore=12,
            spaceAfter=8,
        )

        estilo_celula = ParagraphStyle(
            "CelulaTabela",
            parent=estilos["Normal"],
            fontSize=8,
            leading=10,
        )

        conteudo = []

        # --------------------------------------------------
        # CABEÇALHO
        # --------------------------------------------------

        conteudo.append(Paragraph("RELATÓRIO DA BIBLIOTECA", estilo_titulo))

        data_emissao = datetime.now().strftime("%d/%m/%Y às %H:%M")

        conteudo.append(Paragraph(f"Emitido em: {data_emissao}", estilo_subtitulo))

        conteudo.append(Spacer(1, 20))

        # --------------------------------------------------
        # RESUMO ESTATÍSTICO
        # --------------------------------------------------

        conteudo.append(Paragraph("Resumo estatístico", estilo_secao))

        dados_estatisticas = [
            ["Indicador", "Quantidade"],
            ["Total de livros", estatisticas["total_livros"]],
            ["Total de exemplares", estatisticas["total_exemplares"]],
            ["Total de autores", estatisticas["total_autores"]],
            ["Total de editoras", estatisticas["total_editoras"]],
            ["Total de leitores", estatisticas["total_leitores"]],
            ["Empréstimos ativos", estatisticas["emprestimos_ativos"]],
        ]

        tabela_estatisticas = Table(
            dados_estatisticas,
            colWidths=[75 * mm, 35 * mm],
        )

        tabela_estatisticas.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("BACKGROUND", (0, 1), (0, -1), colors.HexColor("#DBEAFE")),
                    ("TEXTCOLOR", (0, 1), (0, -1), colors.HexColor("#1E3A8A")),
                    ("FONTNAME", (0, 1), (0, -1), "Helvetica-Bold"),
                    ("FONTNAME", (1, 1), (1, -1), "Helvetica"),
                    ("FONTSIZE", (0, 0), (-1, -1), 10),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                    ("PADDING", (0, 0), (-1, -1), 7),
                ]
            )
        )

        conteudo.append(tabela_estatisticas)
        conteudo.append(Spacer(1, 20))

        # --------------------------------------------------
        # RELAÇÃO DE LIVROS
        # --------------------------------------------------

        conteudo.append(Paragraph("Relação de livros cadastrados", estilo_secao))

        dados_livros = [["ID", "Título", "Autor", "Editora", "ISBN", "Ano", "Código"]]

        for livro in livros:

            dados_livros.append(
                [
                    str(livro.id),
                    Paragraph(escape(str(livro.titulo)), estilo_celula),
                    Paragraph(escape(str(livro.autor_nome or "-")), estilo_celula),
                    Paragraph(escape(str(livro.editora_nome or "-")), estilo_celula),
                    Paragraph(escape(str(livro.isbn or "-")), estilo_celula),
                    str(livro.ano or "-"),
                    str(livro.codigo or "-"),
                ]
            )

        if not livros:
            dados_livros.append(["-", "Nenhum livro cadastrado", "-", "-", "-", "-"])

        tabela_livros = Table(
            dados_livros,
            colWidths=[
                12 * mm,
                65 * mm,
                48 * mm,
                48 * mm,
                48 * mm,
                18 * mm,
            ],
            repeatRows=1,
        )

        tabela_livros.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, -1), 8),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                    (
                        "ROWBACKGROUNDS",
                        (0, 1),
                        (-1, -1),
                        [colors.white, colors.HexColor("#F1F5F9")],
                    ),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("ALIGN", (0, 0), (0, -1), "CENTER"),
                    ("PADDING", (0, 0), (-1, -1), 6),
                ]
            )
        )

        conteudo.append(tabela_livros)

        documento.build(conteudo)

    # PDF de Exemplares
    @staticmethod
    def gerar_exemplares(caminho, exemplares):

        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4, landscape
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import mm
        from reportlab.platypus import (
            SimpleDocTemplate,
            Paragraph,
            Spacer,
            Table,
            TableStyle,
        )
        from xml.sax.saxutils import escape
        from datetime import datetime

        documento = SimpleDocTemplate(
            caminho,
            pagesize=landscape(A4),
            rightMargin=15 * mm,
            leftMargin=15 * mm,
            topMargin=15 * mm,
            bottomMargin=15 * mm,
        )

        estilos = getSampleStyleSheet()

        conteudo = []

        titulo = ParagraphStyle(
            "TituloExemplares",
            parent=estilos["Title"],
            fontSize=18,
            textColor=colors.HexColor("#1E3A8A"),
            spaceAfter=8,
        )

        estilo_secao = ParagraphStyle(
            "SecaoExemplares",
            parent=estilos["Heading2"],
            fontSize=12,
            textColor=colors.HexColor("#1E3A8A"),
        )

        estilo_celula = ParagraphStyle(
            "CelulaExemplares",
            parent=estilos["Normal"],
            fontSize=8,
        )

        conteudo.append(Paragraph("Relatório de Exemplares", titulo))

        conteudo.append(
            Paragraph(
                f"Emitido em: {datetime.now().strftime('%d/%m/%Y %H:%M')}",
                estilos["Normal"],
            )
        )

        conteudo.append(Spacer(1, 8 * mm))

        total = len(exemplares)

        disponiveis = sum(1 for e in exemplares if e["status"] == "Disponível")

        emprestados = sum(1 for e in exemplares if e["status"] == "Emprestado")

        conteudo.append(Paragraph("Resumo estatístico", estilo_secao))

        dados_resumo = [
            ["Total de exemplares", "Disponíveis", "Emprestados"],
            [str(total), str(disponiveis), str(emprestados)],
        ]

        tabela_resumo = Table(
            dados_resumo,
            colWidths=[70 * mm, 70 * mm, 70 * mm],
        )

        tabela_resumo.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                    ("PADDING", (0, 0), (-1, -1), 7),
                ]
            )
        )

        conteudo.append(tabela_resumo)
        conteudo.append(Spacer(1, 8 * mm))

        conteudo.append(Paragraph("Relação de exemplares cadastrados", estilo_secao))

        dados = [["Tombo", "Livro", "Autor", "Editora", "Status"]]

        for exemplar in exemplares:

            dados.append(
                [
                    escape(str(exemplar["tombo"])),
                    Paragraph(
                        escape(str(exemplar["livro_titulo"])),
                        estilo_celula,
                    ),
                    Paragraph(
                        escape(str(exemplar["autor_nome"] or "-")),
                        estilo_celula,
                    ),
                    Paragraph(
                        escape(str(exemplar["editora_nome"] or "-")),
                        estilo_celula,
                    ),
                    escape(str(exemplar["status"])),
                ]
            )

        if not exemplares:
            dados.append(["-", "Nenhum exemplar cadastrado", "-", "-", "-"])

        tabela = Table(
            dados,
            colWidths=[
                30 * mm,
                75 * mm,
                45 * mm,
                45 * mm,
                35 * mm,
            ],
            repeatRows=1,
        )

        tabela.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, -1), 8),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                    (
                        "ROWBACKGROUNDS",
                        (0, 1),
                        (-1, -1),
                        [colors.white, colors.HexColor("#F1F5F9")],
                    ),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("PADDING", (0, 0), (-1, -1), 6),
                ]
            )
        )

        conteudo.append(tabela)

        documento.build(conteudo)

    # --------------------------------------------------
    # PDF DE LEITORES
    # --------------------------------------------------

    @staticmethod
    def gerar_leitores(caminho, leitores):

        documento = SimpleDocTemplate(
            caminho,
            pagesize=landscape(A4),
            rightMargin=15 * mm,
            leftMargin=15 * mm,
            topMargin=15 * mm,
            bottomMargin=15 * mm,
        )

        estilos = getSampleStyleSheet()

        estilo_titulo = ParagraphStyle(
            "TituloLeitores",
            parent=estilos["Title"],
            fontSize=20,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#1E3A8A"),
            spaceAfter=8,
        )

        estilo_subtitulo = ParagraphStyle(
            "SubtituloLeitores",
            parent=estilos["Normal"],
            fontSize=10,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#64748B"),
        )

        estilo_celula = ParagraphStyle(
            "CelulaLeitores",
            parent=estilos["Normal"],
            fontSize=8,
            leading=10,
        )

        conteudo = []

        # CABEÇALHO
        conteudo.append(Paragraph("RELATÓRIO DE LEITORES", estilo_titulo))

        data_emissao = datetime.now().strftime("%d/%m/%Y às %H:%M")

        conteudo.append(Paragraph(f"Emitido em: {data_emissao}", estilo_subtitulo))

        conteudo.append(Spacer(1, 20))

        # RESUMO
        total = len(leitores)

        estudantes = sum(1 for leitor in leitores if leitor.tipo_leitor == "Estudante")

        professores = sum(1 for leitor in leitores if leitor.tipo_leitor == "Professor")

        comunidade = sum(1 for leitor in leitores if leitor.tipo_leitor == "Comunidade")

        dados_resumo = [
            ["Indicador", "Quantidade"],
            ["Total de leitores", total],
            ["Estudantes", estudantes],
            ["Professores", professores],
            ["Comunidade", comunidade],
        ]

        tabela_resumo = Table(
            dados_resumo,
            colWidths=[65 * mm, 30 * mm],
        )

        tabela_resumo.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("BACKGROUND", (0, 1), (0, -1), colors.HexColor("#DBEAFE")),
                    ("TEXTCOLOR", (0, 1), (0, -1), colors.HexColor("#1E3A8A")),
                    ("FONTNAME", (0, 1), (0, -1), "Helvetica-Bold"),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                    ("FONTSIZE", (0, 0), (-1, -1), 10),
                    ("PADDING", (0, 0), (-1, -1), 7),
                ]
            )
        )

        conteudo.append(tabela_resumo)
        conteudo.append(Spacer(1, 20))

        # RELAÇÃO DE LEITORES
        dados_leitores = [
            [
                "ID",
                "Nome",
                "Matrícula",
                "Sexo",
                "Tipo",
                "Telefone",
                "E-mail",
            ]
        ]

        for leitor in leitores:

            dados_leitores.append(
                [
                    str(leitor.id),
                    Paragraph(escape(str(leitor.nome)), estilo_celula),
                    str(leitor.matricula or "-"),
                    str(leitor.sexo or "-"),
                    str(leitor.tipo_leitor or "-"),
                    str(leitor.telefone or "-"),
                    Paragraph(escape(str(leitor.email or "-")), estilo_celula),
                ]
            )

        if not leitores:
            dados_leitores.append(
                ["-", "Nenhum leitor cadastrado", "-", "-", "-", "-", "-"]
            )

        tabela_leitores = Table(
            dados_leitores,
            colWidths=[
                12 * mm,
                48 * mm,
                27 * mm,
                22 * mm,
                27 * mm,
                32 * mm,
                57 * mm,
            ],
            repeatRows=1,
        )

        tabela_leitores.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, -1), 8),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                    (
                        "ROWBACKGROUNDS",
                        (0, 1),
                        (-1, -1),
                        [colors.white, colors.HexColor("#F1F5F9")],
                    ),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("ALIGN", (0, 0), (0, -1), "CENTER"),
                    ("PADDING", (0, 0), (-1, -1), 6),
                ]
            )
        )

        conteudo.append(tabela_leitores)

        documento.build(conteudo)

    # PDF de Histórico de Empréstimos
    @staticmethod
    def gerar_historico_emprestimos(caminho, historico):

        documento = SimpleDocTemplate(
            caminho,
            pagesize=landscape(A4),
            rightMargin=15 * mm,
            leftMargin=15 * mm,
            topMargin=15 * mm,
            bottomMargin=15 * mm,
        )

        estilos = getSampleStyleSheet()

        estilo_titulo = ParagraphStyle(
            "TituloHistorico",
            parent=estilos["Title"],
            fontSize=20,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#1E3A8A"),
            spaceAfter=8,
        )

        estilo_subtitulo = ParagraphStyle(
            "SubtituloHistorico",
            parent=estilos["Normal"],
            fontSize=9,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#64748B"),
        )

        estilo_celula = ParagraphStyle(
            "CelulaHistorico",
            parent=estilos["Normal"],
            fontSize=8,
            leading=10,
        )

        conteudo = []

        conteudo.append(Paragraph("HISTÓRICO DE EMPRÉSTIMOS", estilo_titulo))

        data_emissao = datetime.now().strftime("%d/%m/%Y às %H:%M")

        conteudo.append(Paragraph(f"Emitido em: {data_emissao}", estilo_subtitulo))

        conteudo.append(Spacer(1, 15 * mm))

        dados = [["Título", "Tombo", "Leitor", "Data do empréstimo"]]

        for registro in historico:

            titulo, tombo, leitor, data = registro

            try:
                data = datetime.strptime(data, "%Y-%m-%d").strftime("%d/%m/%Y")
            except (ValueError, TypeError):
                pass

            dados.append(
                [
                    Paragraph(escape(str(titulo)), estilo_celula),
                    escape(str(tombo or "-")),
                    Paragraph(escape(str(leitor)), estilo_celula),
                    str(data),
                ]
            )

        if not historico:
            dados.append(["Nenhum empréstimo registrado", "-", "-", "-"])

        tabela = Table(
            dados,
            colWidths=[
                75 * mm,
                30 * mm,
                90 * mm,
                40 * mm,
            ],
            repeatRows=1,
        )

        tabela.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, -1), 8),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                    (
                        "ROWBACKGROUNDS",
                        (0, 1),
                        (-1, -1),
                        [colors.white, colors.HexColor("#F1F5F9")],
                    ),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("PADDING", (0, 0), (-1, -1), 7),
                ]
            )
        )

        conteudo.append(tabela)

        documento.build(conteudo)

    # GERAR ETIQUETAS DE TOMBOS
    @staticmethod
    def gerar_etiquetas(caminho, exemplares):

        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.units import mm
        from reportlab.lib import colors
        from reportlab.graphics.barcode.code128 import Code128
        from reportlab.platypus import Paragraph
        from reportlab.lib.styles import ParagraphStyle
        from xml.sax.saxutils import escape

        if not exemplares:
            raise ValueError("Nenhum exemplar encontrado para gerar etiquetas.")

        largura_pagina, altura_pagina = A4

        # Configuração da folha
        margem_x = 20 * mm
        margem_y = 10 * mm

        # Espaçamento entre etiquetas
        espacamento_x = 8 * mm
        espacamento_y = 10 * mm

        # Margem interna da moldura
        padding_moldura_x = 1 * mm
        padding_moldura_y = 1 * mm

        # Espessura da borda
        espessura_moldura = 0.4

        # deslocamento_textos = 1 * mm: desloca os dois textos para baixo.
        # deslocamento_textos = 2 * mm: aproxima ainda mais o conjunto do código.
        # deslocamento_textos = 3 * mm: desloca mais para baixo.

        # Título
        deslocamento_textos = 0 * mm

        colunas = 3
        linhas = 11

        etiquetas_por_pagina = colunas * linhas

        largura_etiqueta = (
            largura_pagina - (2 * margem_x) - ((colunas - 1) * espacamento_x)
        ) / colunas

        altura_etiqueta = (
            altura_pagina - (2 * margem_y) - ((linhas - 1) * espacamento_y)
        ) / linhas

        pdf = canvas.Canvas(caminho, pagesize=A4)

        estilo_titulo = ParagraphStyle(
            "TituloEtiqueta",
            fontName="Helvetica-Bold",
            fontSize=7,
            leading=8,
            textColor=colors.black,
            alignment=1,
        )

        estilo_detalhe = ParagraphStyle(
            "DetalheEtiqueta",
            fontName="Helvetica",
            fontSize=6.5,
            leading=7,
            textColor=colors.black,
            alignment=1,
        )

        # Limitar tamanho do texto
        def limitar_texto(texto, limite):
            texto = str(texto or "").strip()

            if len(texto) > limite:
                return texto[:limite].rstrip() + "..."

            return texto

        for indice, exemplar in enumerate(exemplares):

            # Nova página a cada 33 etiquetas
            if indice > 0 and indice % etiquetas_por_pagina == 0:
                pdf.showPage()

            posicao = indice % etiquetas_por_pagina

            coluna = posicao % colunas
            linha = posicao // colunas

            x = margem_x + coluna * (largura_etiqueta + espacamento_x)

            y = (
                altura_pagina
                - margem_y
                - altura_etiqueta
                - linha * (altura_etiqueta + espacamento_y)
            )

            # Dados do exemplar
            titulo = escape(limitar_texto(exemplar["livro_titulo"], 30))

            tombo = escape(str(exemplar["tombo"]))

            autor = escape(limitar_texto(exemplar["autor_nome"] or "-", 36))

            paragrafo_titulo = Paragraph(
                titulo,
                estilo_titulo,
            )

            _, altura_titulo = paragrafo_titulo.wrap(
                largura_etiqueta - 5 * mm,
                7 * mm,
            )

            paragrafo_titulo.drawOn(
                pdf,
                x + 2.5 * mm,
                y + altura_etiqueta - altura_titulo - 1 * mm - deslocamento_textos,
            )

            # Tombo e autor
            detalhe = limitar_texto(
                f'{exemplar["tombo"]} - {exemplar["autor_nome"] or "-"}',
                36,
            )

            paragrafo_detalhe = Paragraph(
                escape(detalhe),
                estilo_detalhe,
            )

            _, altura_detalhe = paragrafo_detalhe.wrap(
                largura_etiqueta - 5 * mm,
                5 * mm,
            )

            paragrafo_detalhe.drawOn(
                pdf,
                x + 2.5 * mm,
                y
                + altura_etiqueta
                - altura_titulo
                - altura_detalhe
                - 2 * mm
                - deslocamento_textos,
            )
            # Código de barras Code 128
            codigo = Code128(
                exemplar["tombo"],
                barHeight=7 * mm,
                barWidth=0.40 * mm,
                humanReadable=False,
            )

            codigo.drawOn(
                pdf,
                x + (largura_etiqueta - codigo.width) / 2,
                y + 1 * mm,
            )

            # Borda da etiqueta
            pdf.setStrokeColor(colors.black)
            pdf.setLineWidth(espessura_moldura)

            pdf.rect(
                x + padding_moldura_x,
                y + padding_moldura_y,
                largura_etiqueta - (2 * padding_moldura_x),
                altura_etiqueta - (2 * padding_moldura_y),
                stroke=1,
                fill=0,
            )

        pdf.save()

    # --------------------------------------------------
    # PDF DE LEITORES EM ATRASO
    # --------------------------------------------------

    @staticmethod
    def gerar_leitores_em_atraso(caminho, emprestimos):

        documento = SimpleDocTemplate(
            caminho,
            pagesize=landscape(A4),
            rightMargin=15 * mm,
            leftMargin=15 * mm,
            topMargin=15 * mm,
            bottomMargin=15 * mm,
        )

        estilos = getSampleStyleSheet()

        conteudo = []

        estilo_titulo = ParagraphStyle(
            "TituloLeitoresAtraso",
            parent=estilos["Title"],
            fontSize=18,
            textColor=colors.HexColor("#1E3A8A"),
            alignment=TA_CENTER,
            spaceAfter=8,
        )

        estilo_celula = ParagraphStyle(
            "CelulaLeitoresAtraso",
            parent=estilos["Normal"],
            fontSize=8,
            leading=10,
        )

        conteudo.append(Paragraph("RELATÓRIO DE LEITORES EM ATRASO", estilo_titulo))

        conteudo.append(
            Paragraph(
                f"Emitido em: {datetime.now().strftime('%d/%m/%Y às %H:%M')}",
                estilos["Normal"],
            )
        )

        conteudo.append(Spacer(1, 8 * mm))

        total = len(emprestimos)

        leitores = len(set(e.leitor_id for e in emprestimos))

        conteudo.append(
            Paragraph(
                f"Empréstimos atrasados: <b>{total}</b> "
                f"&nbsp;&nbsp;&nbsp; "
                f"Leitores com pendências: <b>{leitores}</b>",
                estilos["Normal"],
            )
        )

        conteudo.append(Spacer(1, 6 * mm))

        dados = [
            [
                "Leitor",
                "Matrícula",
                "Livro",
                "Tombo",
                "Empréstimo",
                "Devolução prevista",
                "Dias em atraso",
            ]
        ]

        hoje = date.today()

        for emprestimo in emprestimos:

            data_prevista = date.fromisoformat(emprestimo.data_prevista)

            dias_atraso = (hoje - data_prevista).days

            dados.append(
                [
                    Paragraph(
                        escape(str(emprestimo.leitor_nome)),
                        estilo_celula,
                    ),
                    str(emprestimo.leitor_matricula),
                    Paragraph(
                        escape(str(emprestimo.livro_titulo)),
                        estilo_celula,
                    ),
                    str(emprestimo.tombo or "-"),
                    date.fromisoformat(emprestimo.data_emprestimo).strftime("%d/%m/%Y"),
                    data_prevista.strftime("%d/%m/%Y"),
                    str(dias_atraso),
                ]
            )

        if not emprestimos:
            dados.append(["-", "-", "Nenhum empréstimo atrasado", "-", "-", "-", "-"])

        tabela = Table(
            dados,
            colWidths=[
                45 * mm,
                25 * mm,
                55 * mm,
                20 * mm,
                30 * mm,
                35 * mm,
                30 * mm,
            ],
            repeatRows=1,
        )

        tabela.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, -1), 8),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                    (
                        "ROWBACKGROUNDS",
                        (0, 1),
                        (-1, -1),
                        [colors.white, colors.HexColor("#F1F5F9")],
                    ),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("ALIGN", (1, 0), (1, -1), "CENTER"),
                    ("ALIGN", (3, 0), (-1, -1), "CENTER"),
                    ("TEXTCOLOR", (6, 1), (6, -1), colors.HexColor("#DC2626")),
                    ("FONTNAME", (6, 1), (6, -1), "Helvetica-Bold"),
                    ("PADDING", (0, 0), (-1, -1), 6),
                ]
            )
        )

        conteudo.append(tabela)

        documento.build(conteudo)
