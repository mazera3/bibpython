# database/migrations/m001_criar_tabela_autores.py
def up(conn):

    conn.execute("""
        CREATE TABLE IF NOT EXISTS autores (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            nome TEXT NOT NULL

        )
    """)
