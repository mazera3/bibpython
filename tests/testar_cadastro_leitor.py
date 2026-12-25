from models.leitor import Leitor
from repositories.leitor_repository import LeitorRepository

repository = LeitorRepository()

# Criar leitor
leitor = Leitor(nome="Teste 1", matricula="123456789", data="2026-12-15")
# leitor = Leitor(nome="Edio Mazera", matricula="253855502", data="2026-12-15")

# Cadastrar
try:

    leitor = repository.adicionar(leitor)

    print("\nLeitor cadastrado com sucesso!")
    print(f"ID: {leitor.id}")
    print(f"Nome: {leitor.nome}")
    print(f"Matrícula: {leitor.matricula}")
    print(f"Data: {leitor.data}")

except Exception as erro:

    print(f"\nErro ao cadastrar leitor: {erro}")
