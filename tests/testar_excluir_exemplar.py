from repositories.exemplar_repository import ExemplarRepository

repository = ExemplarRepository()

exemplar = repository.buscar_por_tombo("1A001")

if exemplar:

    resultado = repository.excluir(exemplar.id)

    if resultado:
        print("Exemplar excluído com sucesso!")
    else:
        print("Não foi possível excluir o exemplar.")

else:

    print("Exemplar não encontrado.")
