def up(conn):

    conn.execute("""
        CREATE TABLE IF NOT EXISTS historico_emprestimos (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            titulo TEXT NOT NULL,

            tombo TEXT,

            leitor TEXT NOT NULL,

            data_emprestimo TEXT NOT NULL

        )
    """)

    # Preserva no histórico os empréstimos que ainda existem.
    conn.execute("""
        INSERT INTO historico_emprestimos (
            titulo,
            tombo,
            leitor,
            data_emprestimo
        )
        SELECT
            l.titulo,
            ex.tombo,
            r.nome,
            e.data_emprestimo
        FROM emprestimos e
        INNER JOIN livros l ON l.id = e.livro_id
        INNER JOIN leitores r ON r.id = e.leitor_id
        LEFT JOIN exemplares ex ON ex.id = e.exemplar_id
    """)
