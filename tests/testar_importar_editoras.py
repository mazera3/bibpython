from services.importacao_service import ImportacaoService

service = ImportacaoService()

dados = [
    {"nome": "Editora Moderna"},
    {"nome": "Editora Saraiva"},
    {"nome": "Editora Atlas"},
]

resultado = service._importar_editoras(dados)

print(resultado)
