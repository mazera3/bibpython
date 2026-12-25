from openpyxl import Workbook
from pathlib import Path

from services.importacao_service import ImportacaoService

# Criar arquivo Excel temporário
caminho = Path("tests/arquivo_importacao_teste.xlsx")

arquivo = Workbook()

# Aba Autores
planilha = arquivo.active
planilha.title = "Autores"

planilha.append(["nome"])
planilha.append(["Autor Teste Integrado A"])
planilha.append(["Autor Teste Integrado B"])
planilha.append([""])

# Aba Editoras
planilha = arquivo.create_sheet("Editoras")

planilha.append(["nome"])
planilha.append(["Editora Teste Integrado A"])
planilha.append(["Editora Teste Integrado B"])

# Aba Leitores
planilha = arquivo.create_sheet("Leitores")

planilha.append(["nome", "matricula", "data"])
planilha.append(["Leitor Teste A", "INT001", "15/05/1990"])
planilha.append(["Leitor Teste B", "INT002", None])

# Aba Livros
planilha = arquivo.create_sheet("Livros")

planilha.append(["titulo", "codigo", "isbn", "ano", "sinopse"])

planilha.append(
    [
        "Livro Teste Integrado A",
        "TESTE-A",
        "9780000000101",
        "2025",
        "Primeiro livro de teste.",
    ]
)

planilha.append(
    [
        "Livro Teste Integrado B",
        "TESTE-B",
        "9780000000102",
        "2026",
        "Segundo livro de teste.",
    ]
)

planilha.append(
    [
        "",
        "TESTE-C",
        "9780000000103",
        "2026",
        "Livro sem título.",
    ]
)

arquivo.save(caminho)

# Executar importação
service = ImportacaoService()

try:
    resultado = service.importar(caminho)

    print("\n========== RESULTADO DA IMPORTAÇÃO ==========")

    print("\nREGISTROS IMPORTADOS:")

    for entidade, quantidade in resultado["importados"].items():
        print(f"{entidade.capitalize()}: {quantidade}")

    print("\nDUPLICADOS:")

    for entidade, quantidade in resultado["duplicados"].items():
        print(f"{entidade.capitalize()}: {quantidade}")

    print("\nERROS:")

    for erro in resultado["erros"]:
        print(erro)

    print("\nRESUMO:")
    print(f"Total importados: {resultado['total_importados']}")
    print(f"Total duplicados: {resultado['total_duplicados']}")
    print(f"Total de erros: {resultado['total_erros']}")

finally:
    if caminho.exists():
        caminho.unlink()
