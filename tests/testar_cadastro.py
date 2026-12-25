from models.livro import Livro
from repositories.livro_repository import LivroRepository

repository = LivroRepository()

livro = Livro(titulo="Aprendendo Python 3", autor="Novo Autor 3", ano="2026")

repository.adicionar(livro)

print("Livro cadastrado!")
