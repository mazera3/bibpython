import sys
from pathlib import Path

from services.autenticacao_service import AutenticacaoService
from database.conexao import BancoDados

# Adiciona a raiz do projeto ao caminho de importação
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

service = AutenticacaoService()
banco = BancoDados(inicializar=False)

# Não executar o teste se já existir um PIN cadastrado.
if service.pin_configurado():
    print("Já existe um PIN cadastrado.")
    print("O teste foi cancelado para preservar sua configuração.")
    raise SystemExit

try:

    print("\n1. Testando cadastro do PIN...")

    service.cadastrar_pin("123456", "123456")

    print("PIN cadastrado com sucesso!")

    print("\n2. Testando PIN correto...")

    resultado = service.verificar_pin("123456")

    assert resultado is True

    print("Autenticação aprovada!")

    print("\n3. Testando PIN incorreto...")

    resultado = service.verificar_pin("654321")

    assert resultado is False

    print("PIN incorreto rejeitado!")

    print("\n4. Testando formato inválido...")

    try:
        service.verificar_pin("123")
        raise AssertionError("O PIN inválido foi aceito.")

    except ValueError:
        print("Formato inválido rejeitado!")

    print("\nTodos os testes foram concluídos!")

finally:

    # Remove somente o PIN temporário criado pelo teste.
    with banco.conectar() as conn:
        conn.execute("""
            DELETE FROM configuracoes
            WHERE chave IN ('pin_salt', 'pin_hash')
            """)
