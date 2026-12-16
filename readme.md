# Instalação do ambiente
```sh
# Criar o diretorio
mkdir bibpython
cd bibpython

# inslalar ambiente
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

#$ No Windows, a ativação será:
.venv\Scripts\activate

# editar com VS Code: localizar o diretorio de instalação
python3 -c "import sys, PySide6; print(sys.executable)"

# Apontar o VS Code para esse Python
Ctrl + Shift + P
Escolher o caminho exato

# Recarreguar a janela do VS Code
Ctrl + Shift + P e executar
Developer: Reload Window
```
# GIT
```sh
# ignora certos arquivos
.gitignore

git init
git remote add origin git@github.com:mazera3/bibpython.git
git branch -M main

# primeiro commit
git add .
git commit -m "primeiro commit"
git push -u origin main

# Prepara ambiente para outro computador executar
pip freeze > requirements.txt
```
# Evolução 1
```sh

bibpython/
│
├── .venv/
│
├── main.py #Inicialização da aplicação
│
├── database/ #	Conexão e estrutura do SQLite
│   ├── __init__.py
│   └── conexao.py
│
├── models/ #Representação dos livros
│   ├── __init__.py
│   └── livro.py
│
├── repositories/ #	Operações no banco de dados
│   ├── __init__.py
│   └── livro_repository.py
│
├── views/ #Interface gráfica
│   ├── __init__.py
│   └── janela_principal.py
│
├── services/ #Regras de negócio
│   └── __init__.py
│
└── requirements.txt

# criar pastas
mkdir -p database models repositories views services styles

# criar os arquivos
touch main.py
touch database/__init__.py
touch database/conexao.py
touch models/__init__.py
touch models/livro.py
touch repositories/__init__.py
touch repositories/livro_repository.py
touch views/__init__.py
touch views/janela_principal.py
touch views/formulario_livro.py
touch views/janela_relatorios.py
touch services/__init__.py
touch services/relatorio_pdf.py
touch services/backup_service.py
touch styles/estilo.qss

# Arquivos de teste
touch testar_atualizacao.py
touch testar_banco.py
touch testar_busca.py
touch testar_exclusao.py
touch testar_modelo.py
touch testar_repositorio.py
touch testar_status.py
touch testar_cadastro.py
touch testar_estatisticas.py
touch testar_relatorios.py
touch testar_pdf.py
touch testar_backup.py
touch testar_restauracao.py
```
# Sistema de Gerenciamento de Biblioteca Desktop

| Etapa | Desenvolvimento | Prioridade |
* | 1 | Organizar a arquitetura | Imediata |
* | 2 | Aprimorar cadastro e edição | Alta |
* | 3 | Implementar empréstimos | Alta |
* | 4 | Melhorar interface gráfica | Alta |
* | 5 | Relatórios e estatísticas | Média |
* | 6 | Backup e restauração | Média |
* | 7 | Gerar executáveis | Final |
```sh
pip install reportlab
pip freeze > requirements.txt

# Instalar o PyInstaller
pip install pyinstaller

# AtualizAR o arquivo de dependências
pip freeze > requirements.txt

# Conferir a instalação
pyinstaller --version

# Gerar o executavel
pyinstaller --noconfirm --clean --windowed --name BibliotecaApp --add-data "styles:styles" main.py
``` 
# Evolução 2
```sh
Tabela leiotores e emprestimos

       LIVROS                 LEITORES
    +-----------+          +-----------+
    | id        |          | id        |
    | titulo    |          | nome      |
    | autor     |          | matricula |
    | isbn      |          | data      |
    +-----+-----+          +-----+-----+
          |                      |
          |                      |
          +----------+-----------+
                     |
                     |
               EMPRESTIMOS
              +-------------+
              | id          |
              | livro_id    |
              | leitor_id   |
              | data_emprestimo
              | data_prevista
              | data_devolucao
              +-------------+

# Criar os arquivos
mkdir database/migrations/
touch database/migrations/__init__.py
touch database/migrations/m001_criar_tabela_livros.py
touch database/migrations/m002_criar_tabela_leitores.py
touch database/migrations/m003_criar_tabela_emprestimos.py

touch models/leitor.py
touch repositories/leitor_repository.py
touch views/leitores_view.py
touch views/formulario_leitor.py

touch models/emprestimo.py
touch repositories/emprestimo_repository.py
touch views/emprestimos_view.py
touch views/formulario_emprestimo.py

touch views/livros_view.py


# ordem
1. Banco de dados: criar as tabelas leitores e emprestimos, preservando os livros existentes.
2. Leitores: implementar cadastro, edição, exclusão e consulta.
3. Empréstimos: implementar empréstimo e devolução.
4. Interface: adicionar as opções Leitores e Empréstimos ao menu principal.
5. Executável: atualizar o PyInstaller e testar tudo.

# testes
touch testar_cadastro_leitor.py
python testar_cadastro_leitor.py

touch testar_listar_leitores.py
touch testar_buscar_leitor.py
touch testar_atualizar_leitor.py
touch testar_excluir_leitor.py

touch testar_livros_view.py

touch testar_leitores_view.py
python testar_leitores_view.py

touch testar_emprestimos.py
python testar_emprestimos.py

touch testar_emprestimos_view.py

touch testar_inicio_view.py
python testar_inicio_view.py

touch views/inicio_view.py
touch views/sistema_view.py

git add .
git commit -m "novo modulo leitor e refatoração da janela principal"
git push -u origin main

git add .
git commit -m "novos modulos emprestomos, sistemas e refatoração de estatisticas"
git push -u origin main