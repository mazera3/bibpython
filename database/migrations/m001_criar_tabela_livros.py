def up(conn):

    conn.execute("""
        CREATE TABLE IF NOT EXISTS livros (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            titulo TEXT NOT NULL,

            autor TEXT NOT NULL,

            isbn TEXT,

            ano TEXT,

            status TEXT DEFAULT 'Disponível'

        )
    """)
