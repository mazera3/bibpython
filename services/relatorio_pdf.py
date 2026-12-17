# services/relatorio_pdf.py
from datetime import datetime
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle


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

        # Cabeçalho
        conteudo.append(Paragraph("RELATÓRIO DA BIBLIOTECA", estilo_titulo))

        data_emissao = datetime.now().strftime("%d/%m/%Y às %H:%M")

        conteudo.append(Paragraph(f"Emitido em: {data_emissao}", estilo_subtitulo))

        conteudo.append(Spacer(1, 20))

        # Estatísticas
        conteudo.append(Paragraph("Resumo estatístico", estilo_secao))

        dados_estatisticas = [
            ["Total de livros", estatisticas["total"]],
            ["Disponíveis", estatisticas["disponiveis"]],
            ["Emprestados", estatisticas["emprestados"]],
            [
                "Percentual emprestado",
                f'{estatisticas["percentual_emprestados"]}%',
            ],
        ]

        tabela_estatisticas = Table(
            dados_estatisticas,
            colWidths=[65 * mm, 35 * mm],
        )

        tabela_estatisticas.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#DBEAFE")),
                    ("TEXTCOLOR", (0, 0), (0, -1), colors.HexColor("#1E3A8A")),
                    ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
                    ("FONTSIZE", (0, 0), (-1, -1), 10),
                    ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                    ("PADDING", (0, 0), (-1, -1), 7),
                ]
            )
        )

        conteudo.append(tabela_estatisticas)
        conteudo.append(Spacer(1, 20))

        # Relação de livros
        conteudo.append(Paragraph("Relação de livros cadastrados", estilo_secao))

        dados_livros = [["ID", "Título", "Autor", "Editora", "ISBN", "Ano", "Status"]]

        for livro in livros:

            dados_livros.append(
                [
                    str(livro.id),
                    Paragraph(escape(str(livro.titulo)), estilo_celula),
                    Paragraph(escape(str(livro.autor_nome or "-")), estilo_celula),
                    Paragraph(escape(str(livro.editora_nome or "-")), estilo_celula),
                    Paragraph(escape(str(livro.isbn or "-")), estilo_celula),
                    str(livro.ano or "-"),
                    str(livro.status),
                ]
            )

        if not livros:
            dados_livros.append(
                ["-", "Nenhum livro cadastrado", "-", "-", "-", "-", "-"]
            )

        tabela_livros = Table(
            dados_livros,
            colWidths=[
                12 * mm,
                55 * mm,
                43 * mm,
                43 * mm,
                42 * mm,
                18 * mm,
                22 * mm,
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
