from repositories.livro_repository import LivroRepository
from repositories.autor_repository import AutorRepository
from repositories.editora_repository import EditoraRepository

from models.livro import Livro
from models.autor import Autor
from models.editora import Editora

from uuid import uuid4

# Instanciando os repositórios
livros_repo = LivroRepository()
autores_repo = AutorRepository()
editoras_repo = EditoraRepository()

# Identificador para evitar conflitos com outros testes
codigo_teste = uuid4().hex[:8]

autor = None
editora = None
livro = None

try:

    # 1. CADASTRAR AUTOR
    print("\n--- CADASTRAR AUTOR ---")

    autor = Autor(nome=f"Machado de Assis {codigo_teste}")
    autores_repo.adicionar(autor)

    print(f"Autor cadastrado: {autor.id} - {autor.nome}")

    # 2. CADASTRAR EDITORA
    print("\n--- CADASTRAR EDITORA ---")

    editora = Editora(nome=f"Companhia das Letras {codigo_teste}")
    editoras_repo.adicionar(editora)

    print(f"Editora cadastrada: {editora.id} - {editora.nome}")

    # 3. CADASTRAR LIVRO
    print("\n--- CADASTRAR LIVRO ---")

    livro = Livro(
        titulo=f"Dom Casmurro {codigo_teste}",
        id_autor=autor.id,
        id_editora=editora.id,
        isbn="9788535902778",
        ano="1899",
        codigo=f"TESTE-{codigo_teste}",
        sinopse="Romance de Machado de Assis.",
    )

    livros_repo.adicionar(livro)

    print(f"Livro cadastrado: {livro.id} - {livro.titulo}")

    # 4. LISTAR LIVROS
    print("\n--- LISTAR LIVROS ---")

    livros = livros_repo.listar()

    livro_encontrado = next((item for item in livros if item.id == livro.id), None)

    assert livro_encontrado is not None

    print(f"Título: {livro_encontrado.titulo}")
    print(f"Autor: {livro_encontrado.autor_nome}")
    print(f"Editora: {livro_encontrado.editora_nome}")

    assert livro_encontrado.autor_nome == autor.nome
    assert livro_encontrado.editora_nome == editora.nome

    print("Relacionamentos confirmados!")

    # 5. BUSCAR PELO AUTOR
    print("\n--- BUSCAR PELO AUTOR ---")

    resultados = livros_repo.buscar(autor.nome)

    assert any(item.id == livro.id for item in resultados)

    print("Livro encontrado pela busca do autor!")

    # 6. BUSCAR PELA EDITORA
    print("\n--- BUSCAR PELA EDITORA ---")

    resultados = livros_repo.buscar(editora.nome)

    assert any(item.id == livro.id for item in resultados)

    print("Livro encontrado pela busca da editora!")

    # 7. ATUALIZAR LIVRO
    print("\n--- ATUALIZAR LIVRO ---")

    livro.titulo = f"Dom Casmurro - Edição de Teste {codigo_teste}"

    resultado = livros_repo.atualizar(livro)

    assert resultado

    print("Livro atualizado com sucesso!")

    # 8. CONFIRMAR ATUALIZAÇÃO
    print("\n--- CONFIRMAR ATUALIZAÇÃO ---")

    livros = livros_repo.listar()

    livro_atualizado = next((item for item in livros if item.id == livro.id), None)

    assert livro_atualizado is not None
    assert livro_atualizado.titulo == livro.titulo

    print(f"Novo título: {livro_atualizado.titulo}")

    print("\nTODOS OS TESTES PASSARAM!")

finally:

    # 9. LIMPEZA DOS REGISTROS DE TESTE
    print("\n--- LIMPEZA DOS TESTES ---")

    if livro and livro.id:
        livros_repo.excluir(livro.id)
        print("Livro removido.")

    if autor and autor.id:
        autores_repo.excluir(autor.id)
        print("Autor removido.")

    if editora and editora.id:
        editoras_repo.excluir(editora.id)
        print("Editora removida.")
