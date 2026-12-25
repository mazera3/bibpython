from repositories.leitor_repository import LeitorRepository

repository = LeitorRepository()

leitores = repository.listar()

print("\n===== LEITORES CADASTRADOS =====\n")

if not leitores:

    print("Nenhum leitor cadastrado.")

else:

    for leitor in leitores:

        print(f"ID: {leitor.id}")
        print(f"Nome: {leitor.nome}")
        print(f"Matrícula: {leitor.matricula}")
        print(f"Data: {leitor.data}")
        print("-" * 40)

    print(f"\nTotal de leitores: {len(leitores)}")
