import sys
from pathlib import Path

from repositories.tipo_repository import TipoRepository
from models.tipo import Tipo

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

repository = TipoRepository()

# ADICIONAR
print("\n--- TESTE ADICIONAR ---")

tipo = Tipo(nome="Livro")

tipo = repository.adicionar(tipo)

print(f"ID: {tipo.id}")
print(f"Nome: {tipo.nome}")


# LISTAR
print("\n--- TESTE LISTAR ---")

tipos = repository.listar()

for tipo in tipos:
    print(f"{tipo.id} - {tipo.nome}")


# BUSCAR POR ID
print("\n--- TESTE BUSCAR POR ID ---")

tipo_encontrado = repository.buscar(tipo.id)

if tipo_encontrado:
    print(f"{tipo_encontrado.id} - {tipo_encontrado.nome}")


# BUSCAR POR NOME
print("\n--- TESTE BUSCAR POR NOME ---")

resultados = repository.buscar_por_nome("Livro")

for tipo in resultados:
    print(f"{tipo.id} - {tipo.nome}")


# ATUALIZAR
print("\n--- TESTE ATUALIZAR ---")

tipo.nome = "Livro Impresso"

resultado = repository.atualizar(tipo)

print(f"Atualizado: {resultado}")


# TESTAR DUPLICIDADE
print("\n--- TESTE DUPLICIDADE ---")

try:
    repository.adicionar(Tipo(nome="Livro Impresso"))
except ValueError as erro:
    print(f"Duplicidade identificada: {erro}")


# EXCLUIR
print("\n--- TESTE EXCLUIR ---")

resultado = repository.excluir(tipo.id)

print(f"Excluído: {resultado}")


# CONFERIR EXCLUSÃO
print("\n--- CONFERIR EXCLUSÃO ---")

tipos = repository.listar()

for tipo in tipos:
    print(f"{tipo.id} - {tipo.nome}")
