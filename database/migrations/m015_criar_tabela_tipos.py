def up(conn):

    conn.execute("""
        CREATE TABLE IF NOT EXISTS tipos (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            nome TEXT NOT NULL
        )
    """)

    conn.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS idx_tipos_nome_unico
        ON tipos(nome COLLATE NOCASE)
    """)
