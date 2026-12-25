from repositories.livro_repository import LivroRepository


repository = LivroRepository()


termo = input("Digite o título ou autor que deseja pesquisar: ")

livros = repository.buscar(termo)


print(f"\nResultados encontrados: {len(livros)}")

for livro in livros:

    print("-" * 40)

    print("ID:", livro.id)
    print("Título:", livro.titulo)
    print("Autor:", livro.autor)
    print("Status:", livro.status)