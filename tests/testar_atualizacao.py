from repositories.livro_repository import LivroRepository


repository = LivroRepository()


# Buscando o livro pelo ID
livros = repository.buscar("Python para Iniciantes")

if livros:

    livro = livros[0]

    print("Dados originais:")
    print(livro.titulo)
    print(livro.autor)

    # Alterando os dados
    livro.titulo = "Python - Guia de Estudos"
    livro.autor = "Novo Autor"

    # Salvando as alterações
    resultado = repository.atualizar(livro)

    if resultado:
        print("\nLivro atualizado com sucesso!")
    else:
        print("\nNão foi possível atualizar o livro.")

else:

    print("Livro não encontrado.")