def up(conn):

    conn.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS idx_autores_nome_unico
        ON autores(nome)
    """)
