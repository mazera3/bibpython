from . import m001_criar_tabela_autores
from . import m002_criar_tabela_editoras
from . import m003_criar_tabela_livros
from . import m004_criar_tabela_leitores
from . import m005_criar_tabela_emprestimos
from . import m006_criar_tabela_exemplares
from . import m007_adicionar_exemplar_id_emprestimos
from . import m008_tornar_data_leitor_opcional
from . import m009_unico_isbn_livros
from . import m010_unico_nome_autores
from . import m011_unico_nome_editoras

MIGRATIONS = [
    ("m001_criar_tabela_autores", m001_criar_tabela_autores),
    ("m002_criar_tabela_editoras", m002_criar_tabela_editoras),
    ("m003_criar_tabela_livros", m003_criar_tabela_livros),
    ("m004_criar_tabela_leitores", m004_criar_tabela_leitores),
    ("m005_criar_tabela_emprestimos", m005_criar_tabela_emprestimos),
    ("m006_criar_tabela_exemplares", m006_criar_tabela_exemplares),
    ("m007_adicionar_exemplar_id_emprestimos", m007_adicionar_exemplar_id_emprestimos),
    ("m008_tornar_data_leitor_opcional", m008_tornar_data_leitor_opcional),
    ("m009_unico_isbn_livros", m009_unico_isbn_livros),
    ("m010_unico_nome_autores", m010_unico_nome_autores),
    ("m011_unico_nome_editoras", m011_unico_nome_editoras),
]
