def up(conn):

    conn.execute("""
        CREATE TABLE IF NOT EXISTS configuracoes (
            chave TEXT PRIMARY KEY,
            valor TEXT NOT NULL
        )
    """)

    conn.execute("""
        INSERT OR IGNORE INTO configuracoes (chave, valor)
        VALUES ('prazo_emprestimo', '14')
    """)
