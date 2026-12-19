def up(conn):

    conn.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS idx_editoras_nome_unico
        ON editoras(nome)
    """)
