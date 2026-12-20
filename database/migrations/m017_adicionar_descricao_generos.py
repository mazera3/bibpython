def up(conn):

    conn.execute("""
        ALTER TABLE generos
        ADD COLUMN descricao TEXT
    """)
