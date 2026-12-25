from repositories.livro_repository import LivroRepository


repository = LivroRepository()


# Escolhendo um livro
livro_id = 1


# Alternando o status
resultado = repository.alternar_status(livro_id)


if resultado:

    print("Status alterado com sucesso!")

else:

    print("Livro não encontrado.")


# Consultando novamente
livros = repository.listar()


for livro in livros:

    if livro.id == livro_id:

        print("\nDados do livro:")
        print("Título:", livro.titulo)
        print("Status:", livro.status)