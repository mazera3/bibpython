def up(conn):

    # Remove uma tabela temporária de uma tentativa anterior,
    # caso exista.
    conn.execute("DROP TABLE IF EXISTS leitores_novo")

    # Cria a nova tabela com data opcional
    conn.execute("""
        CREATE TABLE leitores_novo (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            nome TEXT NOT NULL,

            matricula TEXT NOT NULL UNIQUE,

            data TEXT

        )
    """)

    # Copia os leitores existentes
    conn.execute("""
        INSERT INTO leitores_novo (
            id,
            nome,
            matricula,
            data
        )
        SELECT
            id,
            nome,
            matricula,
            data
        FROM leitores
    """)

    # Substitui a tabela antiga
    conn.execute("DROP TABLE leitores")

    conn.execute("""
        ALTER TABLE leitores_novo
        RENAME TO leitores
    """)
