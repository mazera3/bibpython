from services.importacao_service import ImportacaoService

service = ImportacaoService()

dados = {
    "livros": [
        {"titulo": "Livro existente", "isbn": "999888777"},
        {"titulo": "Livro novo", "isbn": "111222333"},
        {"titulo": "Livro sem ISBN", "isbn": None},
    ],
    "autores": [
        {"nome": "Autor 1"},
        {"nome": "Machado de Assis"},
    ],
    "editoras": [
        {"nome": "Teste 1"},
        {"nome": "Editora Nova"},
    ],
    "leitores": [
        {"nome": "Leitor existente", "matricula": "253855502"},
        {"nome": "Leitor novo", "matricula": "987654321"},
    ],
}

validos, duplicados = service._filtrar_duplicados(dados)

print("\nREGISTROS VÁLIDOS:")
for entidade, registros in validos.items():
    print(entidade, registros)

print("\nDUPLICADOS:")
for entidade, quantidade in duplicados.items():
    print(entidade, quantidade)
