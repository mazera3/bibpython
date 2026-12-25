from services.exemplar_service import ExemplarService

service = ExemplarService()

livro_id = 3
quantidade = 2

try:

    exemplares = service.adicionar_exemplares(livro_id, quantidade)

    print("\nExemplares cadastrados:")

    for exemplar in exemplares:
        print(exemplar.id, exemplar.tombo, exemplar.status)

except ValueError as erro:

    print("Erro:", erro)
