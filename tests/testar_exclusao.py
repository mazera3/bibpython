from repositories.livro_repository import LivroRepository


repository = LivroRepository()


# Escolhendo o livro que será excluído
livro_id = 2


# Buscando antes de excluir
livros = repository.buscar("Python - Guia de Estudos")

if livros:

    livro = livros[0]

    print("Livro encontrado:")
    print(livro.titulo)

    confirmar = input("\nDeseja realmente excluir? (s/n): ")

    if confirmar.lower() == "s":

        resultado = repository.excluir(livro_id)

        if resultado:
            print("\nLivro excluído com sucesso!")
        else:
            print("\nNão foi possível excluir o livro.")

    else:
        print("\nOperação cancelada.")

else:

    print("Livro não encontrado.")