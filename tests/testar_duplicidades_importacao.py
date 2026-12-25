from services.importacao_service import ImportacaoService

service = ImportacaoService()

dados = {
    "livros": [
        {"titulo": "Livro A", "isbn": "978-85-1234-567-8"},
        {"titulo": "Livro B", "isbn": "978-85-1234-567-8"},
        {"titulo": "Livro C", "isbn": None},
        {"titulo": "Livro D", "isbn": None},
    ],
    "autores": [
        {"nome": "Machado de Assis"},
        {"nome": "machado de assis"},
        {"nome": "José de Alencar"},
    ],
    "editoras": [
        {"nome": "Editora Exemplo"},
        {"nome": "Editora Exemplo"},
    ],
    "leitores": [
        {"nome": "João", "matricula": "123"},
        {"nome": "Maria", "matricula": "123"},
    ],
}

erros = service._verificar_duplicidades_arquivo(dados)

for erro in erros:
    print(erro)
