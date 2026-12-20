def up(conn):

    conn.execute("""
        ALTER TABLE livros
        ADD COLUMN id_genero INTEGER
        REFERENCES generos(id)
    """)

    conn.execute("""
        ALTER TABLE livros
        ADD COLUMN id_tipo INTEGER
        REFERENCES tipos(id)
    """)
