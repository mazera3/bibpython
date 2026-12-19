def up(conn):

    conn.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS idx_livros_isbn_unico
        ON livros(isbn)
        WHERE isbn IS NOT NULL
          AND TRIM(isbn) <> ''
    """)
