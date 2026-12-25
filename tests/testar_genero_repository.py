import sys
from pathlib import Path

from repositories.genero_repository import GeneroRepository
from models.genero import Genero

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

repository = GeneroRepository()


# ADICIONAR
print("\n--- TESTE ADICIONAR ---")

genero = Genero(nome="Literatura Infantil")

genero = repository.adicionar(genero)

print(f"ID: {genero.id}")
print(f"Nome: {genero.nome}")


# LISTAR
print("\n--- TESTE LISTAR ---")

generos = repository.listar()

for genero in generos:
    print(f"{genero.id} - {genero.nome}")


# BUSCAR POR ID
print("\n--- TESTE BUSCAR POR ID ---")

genero_encontrado = repository.buscar(genero.id)

if genero_encontrado:
    print(f"{genero_encontrado.id} - {genero_encontrado.nome}")


# BUSCAR POR NOME
print("\n--- TESTE BUSCAR POR NOME ---")

resultados = repository.buscar_por_nome("Literatura")

for genero in resultados:
    print(f"{genero.id} - {genero.nome}")


# ATUALIZAR
print("\n--- TESTE ATUALIZAR ---")

genero.nome = "Literatura Infantil Atualizada"

resultado = repository.atualizar(genero)

print(f"Atualizado: {resultado}")


# TESTAR DUPLICIDADE
print("\n--- TESTE DUPLICIDADE ---")

try:
    repository.adicionar(Genero(nome="Literatura Infantil Atualizada"))
except ValueError as erro:
    print(f"Duplicidade identificada: {erro}")


# EXCLUIR
print("\n--- TESTE EXCLUIR ---")

resultado = repository.excluir(genero.id)

print(f"Excluído: {resultado}")


# CONFERIR EXCLUSÃO
print("\n--- CONFERIR EXCLUSÃO ---")

generos = repository.listar()

for genero in generos:
    print(f"{genero.id} - {genero.nome}")
