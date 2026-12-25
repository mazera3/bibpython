from services.importacao_service import ImportacaoService

service = ImportacaoService()

dados = [
    {"nome": "Machado de Assis"},
    {"nome": "José de Alencar"},
    {"nome": "Clarice Lispector"},
]

resultado = service._importar_autores(dados)

print(resultado)
