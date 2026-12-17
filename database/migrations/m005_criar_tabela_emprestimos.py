# database/migrations/m005_criar_tabela_emprestimos.py
def up(conn):

    conn.execute("""
        CREATE TABLE IF NOT EXISTS emprestimos (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            livro_id INTEGER NOT NULL,

            leitor_id INTEGER NOT NULL,

            data_emprestimo TEXT NOT NULL,

            data_prevista TEXT NOT NULL,

            data_devolucao TEXT,

            FOREIGN KEY (livro_id) REFERENCES livros(id),

            FOREIGN KEY (leitor_id) REFERENCES leitores(id)

        )
    """)
