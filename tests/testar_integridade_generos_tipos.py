import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from repositories.genero_repository import GeneroRepository
from repositories.tipo_repository import TipoRepository
from repositories.livro_repository import LivroRepository
from models.genero import Genero
from models.tipo import Tipo

genero_repo = GeneroRepository()
tipo_repo = TipoRepository()
livro_repo = LivroRepository()


# CRIAR GÊNERO
print("\n--- CRIAR GÊNERO ---")

genero = genero_repo.adicionar(Genero(nome="Gênero Teste Integridade"))

print(f"Gênero criado: {genero.id}")


# CRIAR TIPO
print("\n--- CRIAR TIPO ---")

tipo = tipo_repo.adicionar(Tipo(nome="Tipo Teste Integridade"))

print(f"Tipo criado: {tipo.id}")


# VERIFICAR EXCLUSÃO SEM RELACIONAMENTO
print("\n--- EXCLUSÃO SEM RELACIONAMENTO ---")

resultado = genero_repo.excluir(genero.id)
print(f"Gênero excluído: {resultado}")

resultado = tipo_repo.excluir(tipo.id)
print(f"Tipo excluído: {resultado}")
