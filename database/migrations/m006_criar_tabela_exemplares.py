def up(conn):

    conn.execute("""
        CREATE TABLE IF NOT EXISTS exemplares (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            livro_id INTEGER NOT NULL,

            tombo TEXT NOT NULL UNIQUE,

            status TEXT NOT NULL DEFAULT 'Disponível',

            FOREIGN KEY (livro_id) REFERENCES livros(id)

        )
    """)
