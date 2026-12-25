import sys
from pathlib import Path

# Adiciona a raiz do projeto ao caminho de busca do Python
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from repositories.leitor_repository import LeitorRepository
from models.leitor import Leitor

repository = LeitorRepository()


def testar_adicionar():
    print("\n--- TESTE ADICIONAR ---")

    leitor = Leitor(
        nome="  joão   da silva ",
        matricula="TESTE001",
        data="2026-12-19",
        sexo="Masculino",
        telefone="47999999999",
        email="joao.teste@email.com",
        tipo_leitor="Estudante",
    )

    resultado = repository.adicionar(leitor)

    print(f"ID: {resultado.id}")
    print(f"Nome: {resultado.nome}")
    print(f"Matrícula: {resultado.matricula}")
    print(f"Sexo: {resultado.sexo}")
    print(f"Telefone: {resultado.telefone}")
    print(f"E-mail: {resultado.email}")
    print(f"Tipo: {resultado.tipo_leitor}")

    return resultado.id


def testar_listar():
    print("\n--- TESTE LISTAR ---")

    leitores = repository.listar()

    for leitor in leitores:
        print(
            leitor.id,
            leitor.nome,
            leitor.matricula,
            leitor.sexo,
            leitor.telefone,
            leitor.email,
            leitor.tipo_leitor,
        )


def testar_buscar():
    print("\n--- TESTE BUSCAR ---")

    leitores = repository.buscar("joão")

    for leitor in leitores:
        print(leitor.id, leitor.nome, leitor.matricula)


def testar_atualizar(leitor_id):
    print("\n--- TESTE ATUALIZAR ---")

    leitor = Leitor(
        id=leitor_id,
        nome="joão atualizado",
        matricula="TESTE001",
        data="2026-12-19",
        sexo="Masculino",
        telefone="47988888888",
        email="joao.atualizado@email.com",
        tipo_leitor="Professor",
    )

    resultado = repository.atualizar(leitor)

    print("Atualizado:", resultado)


def testar_validacao():
    print("\n--- TESTE VALIDAÇÃO ---")

    leitor = Leitor(
        nome="Leitor inválido",
        matricula="TESTE002",
        sexo="Inválido",
        tipo_leitor="Estudante",
    )

    try:
        repository.adicionar(leitor)
    except ValueError as erro:
        print("Validação funcionando:", erro)


def testar_excluir(leitor_id):
    print("\n--- TESTE EXCLUIR ---")

    resultado = repository.excluir(leitor_id)

    print("Excluído:", resultado)


if __name__ == "__main__":

    try:
        leitor_id = testar_adicionar()

        testar_listar()
        testar_buscar()
        testar_atualizar(leitor_id)
        testar_validacao()
        testar_excluir(leitor_id)

        print("\nTodos os testes foram executados!")

    except Exception as erro:
        print("\nERRO NO TESTE:", erro)
