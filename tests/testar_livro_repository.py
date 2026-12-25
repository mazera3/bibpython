import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from repositories.livro_repository import LivroRepository
from repositories.autor_repository import AutorRepository
from repositories.genero_repository import GeneroRepository
from repositories.tipo_repository import TipoRepository

from models.livro import Livro
from models.autor import Autor
from models.genero import Genero
from models.tipo import Tipo

livro_repo = LivroRepository()
autor_repo = AutorRepository()
genero_repo = GeneroRepository()
tipo_repo = TipoRepository()


# PREPARAR RELACIONAMENTOS
print("\n--- PREPARAR RELACIONAMENTOS ---")

autor = autor_repo.adicionar(Autor(nome="Autor Teste Genero Tipo"))

genero = genero_repo.adicionar(Genero(nome="Gênero Teste Livro"))

tipo = tipo_repo.adicionar(Tipo(nome="Tipo Teste Livro"))

print(f"Autor: {autor.nome} - ID: {autor.id}")
print(f"Gênero: {genero.nome} - ID: {genero.id}")
print(f"Tipo: {tipo.nome} - ID: {tipo.id}")


# ADICIONAR LIVRO
print("\n--- TESTE ADICIONAR ---")

livro = Livro(
    titulo="Livro Teste Genero Tipo",
    id_autor=autor.id,
    id_genero=genero.id,
    id_tipo=tipo.id,
)

livro = livro_repo.adicionar(livro)

print(f"ID: {livro.id}")
print(f"Título: {livro.titulo}")


# BUSCAR POR ID
print("\n--- TESTE BUSCAR POR ID ---")

livro_encontrado = livro_repo.buscar_por_id(livro.id)

print(f"Título: {livro_encontrado.titulo}")
print(f"Autor: {livro_encontrado.autor_nome}")
print(f"Gênero: {livro_encontrado.genero_nome}")
print(f"Tipo: {livro_encontrado.tipo_nome}")


# LISTAR
print("\n--- TESTE LISTAR ---")

livros = livro_repo.listar()

for item in livros:
    print(f"{item.id} - {item.titulo} - " f"{item.genero_nome} - {item.tipo_nome}")


# BUSCAR
print("\n--- TESTE BUSCAR ---")

resultados = livro_repo.buscar("Gênero Teste Livro")

for item in resultados:
    print(f"{item.id} - {item.titulo}")


# ATUALIZAR
print("\n--- TESTE ATUALIZAR ---")

livro_encontrado.titulo = "Livro Teste Atualizado"

resultado = livro_repo.atualizar(livro_encontrado)

print(f"Atualizado: {resultado}")


# CONFERIR ATUALIZAÇÃO
print("\n--- CONFERIR ATUALIZAÇÃO ---")

livro_encontrado = livro_repo.buscar_por_id(livro.id)

print(f"Título: {livro_encontrado.titulo}")
print(f"Gênero: {livro_encontrado.genero_nome}")
print(f"Tipo: {livro_encontrado.tipo_nome}")
