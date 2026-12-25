from services.importacao_service import ImportacaoService

service = ImportacaoService()

dados = {
    "autores": [
        {"nome": "Machado de Assis"},
        {"nome": ""},
        {"nome": "José de Alencar"},
    ],
    "editoras": [
        {"nome": "Editora Moderna"},
        {"nome": None},
    ],
    "leitores": [
        {
            "nome": "João da Silva",
            "matricula": "LEIT001",
            "data": None,
        },
        {
            "nome": "Maria Oliveira",
            "matricula": "",
            "data": None,
        },
    ],
    "livros": [
        {"titulo": "Dom Casmurro"},
        {"titulo": ""},
    ],
}

dados_validos, erros = service._validar_registros(dados)

print("\nREGISTROS VÁLIDOS:")

for entidade, registros in dados_validos.items():
    print(f"{entidade}: {len(registros)}")

print("\nERROS ENCONTRADOS:")

for erro in erros:
    print(erro)

print(f"\nTotal de erros: {len(erros)}")
