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
from . import m012_criar_tabela_configuracoes
from . import m013_adicionar_dados_leitores
from . import m014_criar_tabela_generos
from . import m015_criar_tabela_tipos
from . import m016_adicionar_genero_tipo_livros
from . import m017_adicionar_descricao_generos
from . import m018_criar_tabela_historico_emprestimos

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
    ("m012_criar_tabela_configuracoes", m012_criar_tabela_configuracoes),
    ("m013_adicionar_dados_leitores", m013_adicionar_dados_leitores),
    ("m014_criar_tabela_generos", m014_criar_tabela_generos),
    ("m015_criar_tabela_tipos", m015_criar_tabela_tipos),
    ("m016_adicionar_genero_tipo_livros", m016_adicionar_genero_tipo_livros),
    ("m017_adicionar_descricao_generos", m017_adicionar_descricao_generos),
    (
        "m018_criar_tabela_historico_emprestimos",
        m018_criar_tabela_historico_emprestimos,
    ),
]
