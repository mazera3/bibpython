from repositories.editora_repository import EditoraRepository
from models.editora import Editora

repository = EditoraRepository()


# ADICIONAR
print("\n--- TESTE ADICIONAR ---")

editora = Editora(nome="Companhia das Letras")

editora = repository.adicionar(editora)

print(f"ID: {editora.id}")
print(f"Nome: {editora.nome}")


# LISTAR
print("\n--- TESTE LISTAR ---")

editoras = repository.listar()

for editora in editoras:
    print(f"{editora.id} - {editora.nome}")


# BUSCAR
print("\n--- TESTE BUSCAR ---")

resultados = repository.buscar("Companhia")

for editora in resultados:
    print(f"{editora.id} - {editora.nome}")


# ATUALIZAR
print("\n--- TESTE ATUALIZAR ---")

editora.nome = "Companhia das Letras Atualizada"

resultado = repository.atualizar(editora)

print(f"Atualizada: {resultado}")


# EXCLUIR
print("\n--- TESTE EXCLUIR ---")

resultado = repository.excluir(editora.id)

print(f"Excluída: {resultado}")


# CONFERIR EXCLUSÃO
print("\n--- CONFERIR EXCLUSÃO ---")

editoras = repository.listar()

for editora in editoras:
    print(f"{editora.id} - {editora.nome}")
