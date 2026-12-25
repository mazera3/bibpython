from services.importacao_service import ImportacaoService

service = ImportacaoService()

dados = [
    {
        "nome": "João da Silva",
        "matricula": "LEIT001",
        "data": "15/05/1990",
    },
    {
        "nome": "Maria Oliveira",
        "matricula": "LEIT002",
        "data": "20/08/1985",
    },
    {
        "nome": "Pedro Santos",
        "matricula": "LEIT003",
        "data": None,
    },
]

resultado = service._importar_leitores(dados)

print(resultado)
