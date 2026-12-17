# database/migrations/m002_criar_tabela_editoras.py
def up(conn):

    conn.execute("""
        CREATE TABLE IF NOT EXISTS editoras (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            nome TEXT NOT NULL

        )
    """)
