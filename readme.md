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
# Evolução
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
| 7 | Gerar executáveis | Final |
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