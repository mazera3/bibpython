import sys
import sqlite3
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from repositories.genero_repository import GeneroRepository
from repositories.tipo_repository import TipoRepository

genero_repo = GeneroRepository()
tipo_repo = TipoRepository()


# TESTAR EXCLUSÃO DO GÊNERO
print("\n--- TESTAR PROTEÇÃO DO GÊNERO ---")

try:
    resultado = genero_repo.excluir(5)
    print(f"Gênero excluído: {resultado}")

except sqlite3.IntegrityError:
    print("OK! Não foi possível excluir o gênero associado a um livro.")


# TESTAR EXCLUSÃO DO TIPO
print("\n--- TESTAR PROTEÇÃO DO TIPO ---")

try:
    resultado = tipo_repo.excluir(3)
    print(f"Tipo excluído: {resultado}")

except sqlite3.IntegrityError:
    print("OK! Não foi possível excluir o tipo associado a um livro.")


# CONFERIR REGISTROS
print("\n--- CONFERIR REGISTROS ---")

genero = genero_repo.buscar(5)
tipo = tipo_repo.buscar(3)

print(f"Gênero preservado: {genero.nome if genero else 'Não encontrado'}")
print(f"Tipo preservado: {tipo.nome if tipo else 'Não encontrado'}")
