from repositories.exemplar_repository import ExemplarRepository

repository = ExemplarRepository()

print("\n--- Testando busca por livro ---")

# Utilize um ID de livro que exista no seu banco.
livro_id = 1

exemplares = repository.listar_por_livro(livro_id)

for exemplar in exemplares:
    print(exemplar.tombo, exemplar.status)

print("\n--- Contagem de exemplares ---")

print(repository.contar_por_livro(livro_id))

print("\n--- Testando busca por tombo ---")

exemplar = repository.buscar_por_tombo("1A001")

if exemplar:
    print(exemplar.tombo, exemplar.livro_titulo)
else:
    print("Exemplar ainda não cadastrado.")
