import os
import sqlite3
import tempfile
from pathlib import Path
from datetime import date, timedelta

from database.conexao import BancoDados
from models.livro import Livro
from models.leitor import Leitor

from repositories.livro_repository import LivroRepository
from repositories.leitor_repository import LeitorRepository
from repositories.emprestimo_repository import EmprestimoRepository
from models.emprestimo import Emprestimo

# --------------------------------------------------
# PREPARAR BANCO TEMPORÁRIO
# --------------------------------------------------

banco_original = BancoDados()

arquivo_temporario = tempfile.NamedTemporaryFile(suffix=".db", delete=False)

caminho_temporario = Path(arquivo_temporario.name)
arquivo_temporario.close()

# Copiar o banco de forma consistente, inclusive se houver WAL
origem = sqlite3.connect(banco_original.caminho_db)
destino = sqlite3.connect(caminho_temporario)

origem.backup(destino)

origem.close()
destino.close()


# Redirecionar os repositórios para a cópia temporária
inicializador_original = BancoDados.__init__


def inicializador_teste(self, inicializar=True):

    self.caminho_db = caminho_temporario
    self.banco_existia_antes = True


BancoDados.__init__ = inicializador_teste


try:

    livros_repo = LivroRepository()
    leitores_repo = LeitorRepository()
    emprestimos_repo = EmprestimoRepository()

    print("\nINICIANDO TESTES DE EMPRÉSTIMOS\n")

    # --------------------------------------------------
    # CRIAR DADOS DE TESTE
    # --------------------------------------------------

    livro = Livro(
        titulo="Livro de Teste Empréstimo",
        autor="Autor de Teste",
        isbn="TESTE-EMPRESTIMO",
        ano="2026",
    )

    livros_repo.adicionar(livro)

    leitor = Leitor(
        nome="Leitor de Teste Empréstimo",
        matricula="TESTE-EMPRESTIMO",
        data="15/12/2026",
    )

    leitores_repo.adicionar(leitor)

    print("OK - Livro e leitor de teste criados.")

    # --------------------------------------------------
    # TESTE 1 - REGISTRAR EMPRÉSTIMO
    # --------------------------------------------------

    ontem = (date.today() - timedelta(days=1)).isoformat()

    emprestimo = Emprestimo(
        livro_id=livro.id,
        leitor_id=leitor.id,
        data_emprestimo=date.today().isoformat(),
        data_prevista=ontem,
    )

    emprestimos_repo.adicionar(emprestimo)

    assert emprestimo.id is not None

    print("OK - Empréstimo registrado.")

    # --------------------------------------------------
    # TESTE 2 - STATUS DO LIVRO
    # --------------------------------------------------

    livros = livros_repo.listar()

    livro_atual = next(item for item in livros if item.id == livro.id)

    assert livro_atual.status == "Emprestado"

    print("OK - Livro alterado para Emprestado.")

    # --------------------------------------------------
    # TESTE 3 - IMPEDIR EMPRÉSTIMO DUPLICADO
    # --------------------------------------------------

    try:

        emprestimo_duplicado = Emprestimo(
            livro_id=livro.id,
            leitor_id=leitor.id,
            data_emprestimo=date.today().isoformat(),
            data_prevista=date.today().isoformat(),
        )

        emprestimos_repo.adicionar(emprestimo_duplicado)

        raise AssertionError("O sistema permitiu emprestar um livro já emprestado.")

    except ValueError:

        print("OK - Empréstimo duplicado impedido.")

    # --------------------------------------------------
    # TESTE 4 - LISTAR EMPRÉSTIMOS
    # --------------------------------------------------

    emprestimos = emprestimos_repo.listar()

    assert any(item.id == emprestimo.id for item in emprestimos)

    print("OK - Listagem de empréstimos.")

    # --------------------------------------------------
    # TESTE 5 - LISTAR ATIVOS
    # --------------------------------------------------

    ativos = emprestimos_repo.listar_ativos()

    assert any(item.id == emprestimo.id for item in ativos)

    print("OK - Listagem de empréstimos ativos.")

    # --------------------------------------------------
    # TESTE 6 - IDENTIFICAR ATRASADOS
    # --------------------------------------------------

    atrasados = emprestimos_repo.listar_atrasados()

    assert any(item.id == emprestimo.id for item in atrasados)

    print("OK - Identificação de empréstimos atrasados.")

    # --------------------------------------------------
    # TESTE 7 - REGISTRAR DEVOLUÇÃO
    # --------------------------------------------------

    resultado = emprestimos_repo.registrar_devolucao(emprestimo.id)

    assert resultado is True

    print("OK - Devolução registrada.")

    # --------------------------------------------------
    # TESTE 8 - STATUS DO LIVRO APÓS DEVOLUÇÃO
    # --------------------------------------------------

    livros = livros_repo.listar()

    livro_atual = next(item for item in livros if item.id == livro.id)

    assert livro_atual.status == "Disponível"

    print("OK - Livro voltou para Disponível.")

    # --------------------------------------------------
    # TESTE 9 - EMPRÉSTIMO NÃO ESTÁ MAIS ATIVO
    # --------------------------------------------------

    ativos = emprestimos_repo.listar_ativos()

    assert not any(item.id == emprestimo.id for item in ativos)

    print("OK - Empréstimo removido da listagem de ativos.")

    # --------------------------------------------------
    # TESTE 10 - HISTÓRICO PRESERVADO
    # --------------------------------------------------

    emprestimos = emprestimos_repo.listar()

    devolvido = next(item for item in emprestimos if item.id == emprestimo.id)

    assert devolvido.data_devolucao is not None

    print("OK - Histórico do empréstimo preservado.")

    # --------------------------------------------------
    # TESTE 11 - IMPEDIR SEGUNDA DEVOLUÇÃO
    # --------------------------------------------------

    resultado = emprestimos_repo.registrar_devolucao(emprestimo.id)

    assert resultado is False

    print("OK - Segunda devolução impedida.")

    print("\nTODOS OS TESTES FORAM CONCLUÍDOS COM SUCESSO!")

finally:

    BancoDados.__init__ = inicializador_original

    if caminho_temporario.exists():
        os.remove(caminho_temporario)
