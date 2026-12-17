from . import m001_criar_tabela_autores
from . import m002_criar_tabela_editoras
from . import m003_criar_tabela_livros
from . import m004_criar_tabela_leitores
from . import m005_criar_tabela_emprestimos
from . import m006_criar_tabela_exemplares
from . import m007_adicionar_exemplar_id_emprestimos
from . import m008_tornar_data_leitor_opcional

MIGRATIONS = [
    ("m001_criar_tabela_autores", m001_criar_tabela_autores),
    ("m002_criar_tabela_editoras", m002_criar_tabela_editoras),
    ("m003_criar_tabela_livros", m003_criar_tabela_livros),
    ("m004_criar_tabela_leitores", m004_criar_tabela_leitores),
    ("m005_criar_tabela_emprestimos", m005_criar_tabela_emprestimos),
    ("m006_criar_tabela_exemplares", m006_criar_tabela_exemplares),
    ("m007_adicionar_exemplar_id_emprestimos", m007_adicionar_exemplar_id_emprestimos),
    ("m008_tornar_data_leitor_opcional", m008_tornar_data_leitor_opcional),
]
