from services.importacao_service import ImportacaoService

service = ImportacaoService()
# dados corretos
dados = {
    "autores": [
        {"nome": "Machado de Assis"},
        {"nome": "José de Alencar"},
    ]
}

# dados errados
# dados = {"autores": [{"autor": "Machado de Assis"}]}

print(service._validar_estrutura(dados))
