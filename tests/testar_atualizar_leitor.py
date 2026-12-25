from repositories.leitor_repository import LeitorRepository

repository = LeitorRepository()

# Informar o ID do leitor
leitor_id = int(input("\nInforme o ID do leitor: "))

# Buscar leitor
leitores = repository.listar()

leitor = next((l for l in leitores if l.id == leitor_id), None)

if leitor is None:

    print("\nLeitor não encontrado.")

else:

    print(f"\nLeitor: {leitor.nome}")

    # Novos dados
    nome = input("Novo nome: ").strip()
    matricula = input("Nova matrícula: ").strip()

    if nome:
        leitor.nome = nome

    if matricula:
        leitor.matricula = matricula

    # Atualizar
    try:

        if repository.atualizar(leitor):

            print("\nLeitor atualizado com sucesso!")

        else:

            print("\nNenhuma alteração realizada.")

    except Exception as erro:

        print(f"\nErro ao atualizar leitor: {erro}")
