from repositories.leitor_repository import LeitorRepository

repository = LeitorRepository()

leitor_id = int(input("\nInforme o ID do leitor que deseja excluir: "))

# Buscar leitor
leitores = repository.listar()

leitor = next((l for l in leitores if l.id == leitor_id), None)

if leitor is None:

    print("\nLeitor não encontrado.")

else:

    print(f"\nLeitor: {leitor.nome}")
    print(f"Matrícula: {leitor.matricula}")

    confirmacao = input("\nConfirma a exclusão? (S/N): ").strip().upper()

    if confirmacao == "S":

        try:

            if repository.excluir(leitor_id):

                print("\nLeitor excluído com sucesso!")

            else:

                print("\nNão foi possível excluir o leitor.")

        except Exception as erro:

            print(f"\nErro ao excluir leitor: {erro}")

    else:

        print("\nExclusão cancelada.")
