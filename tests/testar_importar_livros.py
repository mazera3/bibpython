from services.importacao_service import ImportacaoService

service = ImportacaoService()

dados = [
    {
        "titulo": "Introdução à Programação",
        "codigo": "1A",
        "isbn": "9781111111111",
        "ano": "2024",
        "sinopse": "Livro de introdução à programação.",
    },
    {
        "titulo": "Python para Iniciantes",
        "codigo": "1B",
        "isbn": "9782222222222",
        "ano": "2025",
        "sinopse": "Fundamentos da linguagem Python.",
    },
    {
        "titulo": "Banco de Dados",
        "codigo": "1C",
        "isbn": "",
        "ano": "2023",
        "sinopse": "",
    },
]

resultado = service._importar_livros(dados)

print(resultado)
