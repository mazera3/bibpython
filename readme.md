# Instalação do ambiente
```sh
# Criar o diretorio
mkdir bibpython
cd bibpython
# ou baixar
git clone https://github.com/mazera3/bibpython
cd bibpython

# inslalar ambiente
python3 -m venv .venv
source .venv/bin/activate
#$ No Windows, a ativação será:
.venv\Scripts\activate

pip install -r requirements.txt
# compilar
pyinstaller Biblioteca.spec
```
# Edição
```sh 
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
pyinstaller --noconfirm --clean --windowed --name Biblioteca --onefile --add-data "styles:styles" main.py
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
``` 
# Evolução 3
```sh
touch database/migrations/m001_criar_tabela_autores.py (OK)
touch database/migrations/m002_criar_tabela_editoras.py (OK)
touch database/migrations/m003_criar_tabela_livros.py (OK)
touch database/migrations/m004_criar_tabela_leitores.py (OK)
touch database/migrations/m005_criar_tabela_emprestimos.py (OK)

touch models/leitor.py (OK)
touch models/autor.py (OK)
touch models/editora.py (OK)

touch repositories/livro_repository.py (OK)
touch repositories/leitor_repository.py (OK)
touch repositories/emprestimo_repository.py (OK)
touch repositories/autor_repository.py (OK)
touch repositories/editora_repository.py (OK)

touch views/inicio_view.py (OK)
touch views/sistema_view.py (OK)
touch views/leitores_view.py (OK)
touch views/livros_view.py (OK)
touch views/emprestimos_view.py (OK)
touch views/autores_view.py (OK)
touch views/editoras_view.py (OK)

touch views/formulario_leitor.py (OK)
touch views/formulario_autor.py (OK)
touch views/formulario_editora.py (OK)

touch tests/testar_autor_repository.py
python -m tests.testar_autor_repository

touch tests/testar_editora_repository.py
python -m tests.testar_editora_repository

touch tests/testar_relacionamento_livros.py
python -m tests.testar_relacionamento_livros

touch tests/testar_autores_view.py
python -m tests.testar_autores_view.py

touch tests/testar_editoras_view.py
python -m tests.testar_editoras_view
```
# Compilação bibpython
```sh
# ********** COMPILAÇÃO NO LINUX ********** 
# Atualizar o arquivo de dependências
pip freeze > requirements.txt
# excluir a compilação anterior
rm -rf build dist
rm Biblioteca.spec
# gerar nova compilação
# --onedir: gera um executável pequeno acompanhado da pasta _internal.
# -- onefile: reúne o interpretador Python, as bibliotecas e os arquivos necessários em um único executável.
pyinstaller --noconfirm --clean --windowed --name Bibpython --onefile --add-data "styles:styles" --add-data "assets:assets" main.py
# ou
rm -rf build dist
pyinstaller Biblioteca.spec

# ********** COMPILAÇÃO NO WINDOWS **********
# Atualizar o arquivo de dependências
pip freeze > requirements.txt
# excluir a compilação anterior
Remove-Item -Recurse -Force .\build, .\dist
Remove-Item -Force .\Biblioteca.spec
# no terminal executar
pyinstaller --clean --noconfirm --windowed --name Bibpython --onefile --icon=biblioteca.ico --add-data "styles;styles" --add-data "assets;assets" main.py
# copiar para pacote-windows
cp dist/Bibpython.exe pacote-windows/
# Criar o script do instalador e compilar
instalador.iss
# usar Inno Setup para gerar instalador
https://jrsoftware.org/inno-setup/downloads

```
# Gerar um instalador no linux
```sh
mkdir -p pacote-linux/DEBIAN
mkdir -p pacote-linux/opt/bibpython
mkdir -p pacote-linux/usr/share/applications
# copiar arquivo gerado
cp dist/Bibpython pacote-linux/opt/bibpython/
nano pacote-linux/DEBIAN/control
touch pacote-linux/usr/share/applications/bibpython.desktop

mkdir -p pacote-linux/usr/share/icons/hicolor/{16x16,32x32,48x48,256x256}/apps

# icones
cp icon-16.png pacote-linux/usr/share/icons/hicolor/16x16/apps/
mv pacote-linux/usr/share/icons/hicolor/16x16/apps/icon-16.png pacote-linux/usr/share/icons/hicolor/16x16/apps/bibpython.png

cp icon-32.png pacote-linux/usr/share/icons/hicolor/32x32/apps/
mv pacote-linux/usr/share/icons/hicolor/32x32/apps/icon-32.png pacote-linux/usr/share/icons/hicolor/32x32/apps/bibpython.png

cp icon-48.png pacote-linux/usr/share/icons/hicolor/48x48/apps/
mv pacote-linux/usr/share/icons/hicolor/48x48/apps/icon-48.png pacote-linux/usr/share/icons/hicolor/48x48/apps/bibpython.png

cp icon-256.png pacote-linux/usr/share/icons/hicolor/256x256/apps/
mv pacote-linux/usr/share/icons/hicolor/256x256/apps/icon-256.png  pacote-linux/usr/share/icons/hicolor/256x256/apps/bibpython.png

# gerar arquivo .deb
dpkg-deb --build pacote-linux bibpython_1.0.0_amd64.deb
dpkg-deb --root-owner-group --build pacote-linux bibpython_1.0.0_amd64.deb

# corrigir permissões
find pacote-linux -type d -exec chmod 755 {} \;
find pacote-linux -type f -exec chmod 644 {} \;
chmod 755 pacote-linux/opt/bibpython/Bibpython

convert biblioteca.png -resize 256x256 biblioteca.ico

# icones para Windows
convert biblioteca.png -resize 16x16 icon-16.png
convert biblioteca.png -resize 32x32 icon-32.png
convert biblioteca.png -resize 48x48 icon-48.png
convert biblioteca.png -resize 256x256 icon-256.png
convert icon-16.png icon-32.png icon-48.png icon-256.png biblioteca.ico

``` 
# Evolução 4
```sh
# migração
touch database/migrations/m006_criar_tabela_exemplares.py
touch database/migrations/m007_adicionar_exemplar_id_emprestimos.py
# model
touch models/exemplar.py
# repositories
touch repositories/exemplar_repository.py
# teste
touch tests/testar_exemplar_repository.py
touch tests/testar_buscar_livro_por_id.py
touch tests/testar_exemplar_service.py
touch tests/testar_excluir_exemplar.py

# services
touch services/exemplar_service.py

touch views/exemplares_view.py
# analise da sintatica
python -m py_compile views/exemplares_view.py

git add .
git commit -m "novos modulos exemplares e refatoração"
git push -u origin main

```
# Evolução 5: importação
```sh
touch services/importacao_service.py
touch views/importacao_view.py


pip install openpyxl
pip install odfpy
touch database/migrations/m008_tornar_data_leitor_opcional.py

git add .
git commit -m "importação concluida"
git push -u origin main

git add .
git commit -m "menu exemplares"
git push -u origin main

git add .
git commit -m "generos e tipos"
git push -u origin main

git add .
git commit -m "generos e tipos - importação"
git push -u origin main

git add .
git commit -m "historico de emprestimos"
git push -u origin main

git add .
git commit -m "autenticação - parte 1"
git push -u origin main

git add .
git commit -m "etiquetas"
git push -u origin main

git add .
git commit -m "importar do bibserve"
git push -u origin main


Correções:
1. No retorno da mensagem acima. preciso uma forma de copiar para a area de tranferencia, ou salvar em arquivo.

2. Em Inicio->estatisticas - fazer 4 colunas de Cards e acrescentar:
Gêneros = ?
Tipos = ?

3. Em Emprestimos -> Novo emprestimo
o tombo não acha letras minusculas 1c149 ≠ 1C149
se digitar errado (por exemplo: XX ou 1c149 ) e der ENTRE retorna a mensagem errada:
Atenção: não existem leitores cadastrados
quando encontra o livro no campo livro retorna o nome, tombo e situação, certo, mas fica muito apertado o espaço, e se o nome for gande, fica oculto, o espaço deve se adequar ao texto ocupado.

3B. Se digito 1c149 ou 1C149 e dou Enter retorna a mensagem: Locaçize um exemplar disponivel pelo tombo
mas se digito 1c149 ou 1C149 e seleciono da lista dai funciona.

3C. Na mensagem de confirmação de devolução tambem o texto muito espaçoso fica oculto

4. Em autores o campo nome fica muto estreito para texto longo. ex: Antonio Augusto Da Costa Faria & Edgard Luiz De Barros
Em Editoras tambem: ex: Companhia Das Letrinhas (Companhia Das Letras)

5. Em Leitores o campo Data deve ter om padrão de formatação. Oje os importados é 2017-12-11, mas aceita qualquer formato.
eu quero na digitação e exibição: 11/12/2017
Gêneros, Tipos e Exemplares ficaram bons!

6. Na geração de etiquetas, quando o nome é longo, ocupa duas linhas e desconfigura a etiqueta. Deve ser assim:
No Titulo (30 caracteres): A Única Esperança: Encontre O Real Sentido Da Vida -> A Única Esperança: Encontre...
No Tombo e Autor (36 caracteres): 1C001 - Tradução De João Ferreira De Almeida -> 1C001 - Tradução De João Ferreira...
O outros relatorios estao corretos!

7. Temos que aplicar a paginação tambem em autores, leitores, editoras e exemplares
7A. Aplicar a paginação em autores resolvido!
7B. Aplicar a paginação em leitores resolvido!
7C. Aplicar a paginação em editoras resolvido!
7D. Aplicar a paginação em exemplares resolvido!

Preciso de um Relatório de leitores como empréstimos atrasados: ⌛ Leitores em Atraso

git add .
git commit -m "ajustes e refatoração"
git push -u origin main

git add .
git commit -m "logo"
git push -u origin main

git add .
git commit -m "compilçação no linux"
git push -u origin main

git add .
git commit -m "refatoração da pesquisa"
git push -u origin main

git add .
git commit -m "refatoração do layout"
git push -u origin main