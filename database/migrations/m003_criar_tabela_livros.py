# database/migrations/m003_criar_tabela_livros.py
def up(conn):

    conn.execute("""
        CREATE TABLE IF NOT EXISTS livros (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            titulo TEXT NOT NULL,

            id_autor INTEGER NOT NULL,

            id_editora INTEGER,

            isbn TEXT,

            ano TEXT,

            codigo TEXT,

            sinopse TEXT,

            status TEXT DEFAULT 'Disponível',

            FOREIGN KEY (id_autor) REFERENCES autores(id),

            FOREIGN KEY (id_editora) REFERENCES editoras(id)

        )
    """)
