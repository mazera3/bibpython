from services.importacao_service import ImportacaoService

service = ImportacaoService()

existentes = service._carregar_chaves_existentes()

for entidade, valores in existentes.items():
    print(f"\n{entidade.upper()}:")
    print(valores)
