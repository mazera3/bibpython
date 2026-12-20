def up(conn):

    conn.execute("""
        CREATE TABLE IF NOT EXISTS generos (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            nome TEXT NOT NULL
        )
    """)

    conn.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS idx_generos_nome_unico
        ON generos(nome COLLATE NOCASE)
    """)
