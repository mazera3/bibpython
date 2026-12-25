from repositories.livro_repository import LivroRepository

repository = LivroRepository()

# Lista os livros cadastrados
livros = repository.listar()

if not livros:
    print("Não existem livros cadastrados.")
else:
    # Seleciona o primeiro livro
    livro_id = livros[0].id

    # Busca pelo ID
    livro = repository.buscar_por_id(livro_id)

    if livro:
        print("\nLivro encontrado:")
        print("ID:", livro.id)
        print("Título:", livro.titulo)
        print("Código:", livro.codigo)
        print("Autor:", livro.autor_nome)
    else:
        print("Livro não encontrado.")
