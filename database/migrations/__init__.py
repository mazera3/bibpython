from . import m001_criar_tabela_livros
from . import m002_criar_tabela_leitores
from . import m003_criar_tabela_emprestimos

# A ordem é importante
MIGRATIONS = [
    ("m001_criar_tabela_livros", m001_criar_tabela_livros),
    ("m002_criar_tabela_leitores", m002_criar_tabela_leitores),
    ("m003_criar_tabela_emprestimos", m003_criar_tabela_emprestimos),
]
