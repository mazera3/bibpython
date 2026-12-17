# database/migrations/m004_criar_tabela_leitores.py
def up(conn):

    conn.execute("""
        CREATE TABLE IF NOT EXISTS leitores (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            nome TEXT NOT NULL,

            matricula TEXT NOT NULL UNIQUE,

            data TEXT NOT NULL

        )
    """)
