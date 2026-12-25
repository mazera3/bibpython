from database.conexao import BancoDados


# Criando uma instância do banco
db = BancoDados()

# Testando a conexão
with db.conectar() as conn:

    resultado = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table'"
    )

    tabelas = resultado.fetchall()

    print("Conexão realizada com sucesso!")
    print("Tabelas encontradas:")

    for tabela in tabelas:
        print(tabela[0])

print("Caminho do banco:")
print(db.caminho_db)