from repositories.livro_repository import LivroRepository

repository = LivroRepository()

estatisticas = repository.obter_estatisticas()

print("\nESTATÍSTICAS DA BIBLIOTECA")
print("----------------------------")

print(f"Total de livros: {estatisticas['total']}")

print(f"Disponíveis: {estatisticas['disponiveis']}")

print(f"Emprestados: {estatisticas['emprestados']}")

print(f"Percentual emprestado: " f"{estatisticas['percentual_emprestados']}%")
