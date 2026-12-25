from models.livro import Livro


livro = Livro(
    titulo="Python para Iniciantes",
    autor="Autor Exemplo",
    isbn="123456789",
    ano="2025"
)


print("Dados do livro:")
print("ID:", livro.id)
print("Título:", livro.titulo)
print("Autor:", livro.autor)
print("ISBN:", livro.isbn)
print("Ano:", livro.ano)
print("Status:", livro.status)