from repositories.leitor_repository import LeitorRepository

repository = LeitorRepository()

termo = input("\nDigite o nome ou matrícula do leitor: ").strip()

if not termo:

    print("Informe um termo para pesquisa.")

else:

    leitores = repository.buscar(termo)

    print("\n===== RESULTADO DA PESQUISA =====\n")

    if not leitores:

        print("Nenhum leitor encontrado.")

    else:

        for leitor in leitores:

            print(f"ID: {leitor.id}")
            print(f"Nome: {leitor.nome}")
            print(f"Matrícula: {leitor.matricula}")
            print(f"Data: {leitor.data}")
            print("-" * 40)

        print(f"\nTotal encontrado: {len(leitores)}")
