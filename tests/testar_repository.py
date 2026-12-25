from repositories.livro_repository import LivroRepository


repository = LivroRepository()

livros = repository.listar()


print(f"\nTotal de livros cadastrados: {len(livros)}")

for livro in livros:

    print("-" * 40)

    print("ID:", livro.id)
    print("Título:", livro.titulo)
    print("Autor:", livro.autor)
    print("ISBN:", livro.isbn)
    print("Ano:", livro.ano)
    print("Status:", livro.status)