def up(conn):

    conn.execute("""
        ALTER TABLE emprestimos
        ADD COLUMN exemplar_id INTEGER
        REFERENCES exemplares(id)
    """)
