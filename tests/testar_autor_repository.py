from repositories.autor_repository import AutorRepository
from models.autor import Autor

repository = AutorRepository()


# ADICIONAR
print("\n--- TESTE ADICIONAR ---")

autor = Autor(nome="Machado de Assis")

autor = repository.adicionar(autor)

print(f"ID: {autor.id}")
print(f"Nome: {autor.nome}")


# LISTAR
print("\n--- TESTE LISTAR ---")

autores = repository.listar()

for autor in autores:
    print(f"{autor.id} - {autor.nome}")


# BUSCAR
print("\n--- TESTE BUSCAR ---")

resultados = repository.buscar("Machado")

for autor in resultados:
    print(f"{autor.id} - {autor.nome}")


# ATUALIZAR
print("\n--- TESTE ATUALIZAR ---")

autor.nome = "Machado de Assis Atualizado"

resultado = repository.atualizar(autor)

print(f"Atualizado: {resultado}")


# EXCLUIR
print("\n--- TESTE EXCLUIR ---")

resultado = repository.excluir(autor.id)

print(f"Excluído: {resultado}")


# CONFERIR EXCLUSÃO
print("\n--- CONFERIR EXCLUSÃO ---")

autores = repository.listar()

for autor in autores:
    print(f"{autor.id} - {autor.nome}")
