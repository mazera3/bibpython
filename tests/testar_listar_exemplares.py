from repositories.exemplar_repository import ExemplarRepository

repo = ExemplarRepository()

exemplares = repo.listar()

for exemplar in exemplares:

    print(
        f"Tombo: {exemplar['tombo']} | "
        f"Livro: {exemplar['livro_titulo']} | "
        f"Autor: {exemplar['autor_nome']} | "
        f"Editora: {exemplar['editora_nome']} | "
        f"Status: {exemplar['status']}"
    )

print(f"\nTotal de exemplares: {len(exemplares)}")
