def up(conn):

    conn.execute("""
        ALTER TABLE leitores
        ADD COLUMN sexo TEXT
    """)

    conn.execute("""
        ALTER TABLE leitores
        ADD COLUMN telefone TEXT
    """)

    conn.execute("""
        ALTER TABLE leitores
        ADD COLUMN email TEXT
    """)

    conn.execute("""
        ALTER TABLE leitores
        ADD COLUMN tipo_leitor TEXT
    """)
