import csv
from pathlib import Path

from openpyxl import load_workbook
from odf.opendocument import load
from odf.table import Table, TableRow, TableCell
from odf.text import P
from odf.teletype import extractText

from repositories.livro_repository import LivroRepository
from repositories.autor_repository import AutorRepository
from repositories.editora_repository import EditoraRepository
from repositories.leitor_repository import LeitorRepository
from repositories.genero_repository import GeneroRepository
from repositories.tipo_repository import TipoRepository


class ImportacaoService:

    # Ler arquivo
    def ler_arquivo(self, caminho, entidade=None):

        caminho = Path(caminho)
        extensao = caminho.suffix.lower()

        if extensao == ".xlsx":
            return self._ler_excel(caminho)

        elif extensao == ".ods":
            return self._ler_ods(caminho)

        elif extensao == ".csv":
            if entidade not in (
                "livros",
                "autores",
                "editoras",
                "generos",
                "tipos",
                "leitores",
            ):
                raise ValueError("Informe uma entidade válida para o CSV.")

            return {entidade: self._ler_csv(caminho)}

        else:
            raise ValueError("Formato de arquivo não suportado.")

    # Ler Excel
    def _ler_excel(self, caminho):

        arquivo = load_workbook(caminho, read_only=True, data_only=True)

        dados = {}

        try:

            for planilha in arquivo.worksheets:

                linhas = planilha.iter_rows(values_only=True)

                # Primeira linha contém os cabeçalhos
                cabecalhos = next(linhas, None)

                if not cabecalhos:
                    continue

                cabecalhos = [
                    str(coluna).strip().lower() if coluna is not None else ""
                    for coluna in cabecalhos
                ]

                registros = []

                for linha in linhas:

                    # Ignora linhas completamente vazias
                    if not any(valor is not None for valor in linha):
                        continue

                    registro = dict(zip(cabecalhos, linha))

                    registros.append(registro)

                dados[planilha.title.strip().lower()] = registros

        finally:
            arquivo.close()

        return dados

    # Ler ODS
    def _ler_ods(self, caminho):

        arquivo = load(caminho)

        dados = {}

        for planilha in arquivo.spreadsheet.getElementsByType(Table):

            nome = planilha.getAttribute("name").strip().lower()

            linhas = []

            for linha in planilha.getElementsByType(TableRow):

                valores = []

                for celula in linha.getElementsByType(TableCell):

                    repeticoes = celula.getAttribute("numbercolumnsrepeated")

                    repeticoes = int(repeticoes or 1)

                    texto = extractText(celula).strip()

                    valor = texto if texto else None

                    valores.extend([valor] * repeticoes)

                # Ignora linhas completamente vazias
                if any(valor is not None for valor in valores):
                    linhas.append(valores)

            if not linhas:
                continue

            cabecalhos = [
                str(coluna).strip().lower() if coluna is not None else ""
                for coluna in linhas[0]
            ]

            registros = []

            for linha in linhas[1:]:

                registro = dict(zip(cabecalhos, linha))

                registros.append(registro)

            dados[nome] = registros

        return dados

    # Ler CSV
    def _ler_csv(self, caminho):
        dados = []

        with open(caminho, "r", encoding="utf-8-sig", newline="") as arquivo:
            leitor = csv.DictReader(arquivo, delimiter=";")

            for linha in leitor:
                registro = {
                    chave.strip().lower(): valor.strip() if valor else None
                    for chave, valor in linha.items()
                    if chave is not None
                }

                if any(registro.values()):
                    dados.append(registro)

        return dados

    # Validar Estrutura
    def _validar_estrutura(self, dados):
        estruturas = {
            "livros": {
                "obrigatorios": {"titulo"},
                "opcionais": {"codigo", "isbn", "ano", "sinopse", "genero", "tipo"},
            },
            "autores": {
                "obrigatorios": {"nome"},
                "opcionais": set(),
            },
            "editoras": {
                "obrigatorios": {"nome"},
                "opcionais": set(),
            },
            "generos": {
                "obrigatorios": {"nome"},
                "opcionais": {"descricao"},
            },
            "tipos": {
                "obrigatorios": {"nome"},
                "opcionais": set(),
            },
            "leitores": {
                "obrigatorios": {"nome", "matricula"},
                "opcionais": {"data"},
            },
        }

        erros = []

        for entidade, registros in dados.items():

            if entidade not in estruturas:
                erros.append(f"Entidade não reconhecida: {entidade}")
                continue

            if not registros:
                continue

            cabecalhos = set(registros[0].keys())

            obrigatorios = estruturas[entidade]["obrigatorios"]

            faltantes = obrigatorios - cabecalhos

            if faltantes:
                erros.append(
                    f"{entidade.capitalize()}: "
                    f"colunas obrigatórias ausentes: "
                    f"{', '.join(sorted(faltantes))}"
                )

        if erros:
            raise ValueError("\n".join(erros))

        return True

    # Validar registros
    def _validar_registros(self, dados):
        campos_obrigatorios = {
            "livros": ["titulo"],
            "autores": ["nome"],
            "editoras": ["nome"],
            "generos": ["nome"],
            "tipos": ["nome"],
            "leitores": ["nome", "matricula"],
        }

        dados_validos = {}
        erros = []

        for entidade, registros in dados.items():
            dados_validos[entidade] = []

            for numero_linha, registro in enumerate(registros, start=2):
                campos_faltantes = []

                for campo in campos_obrigatorios[entidade]:
                    valor = registro.get(campo)

                    if valor is None or not str(valor).strip():
                        campos_faltantes.append(campo)

                if campos_faltantes:
                    erros.append(
                        f"{entidade.capitalize()}, linha {numero_linha}: "
                        f"campos obrigatórios vazios: "
                        f"{', '.join(campos_faltantes)}."
                    )
                    continue

                dados_validos[entidade].append(registro)

        return dados_validos, erros

    # Normalização
    def _normalizar_valor(self, valor):
        if valor is None:
            return ""

        return " ".join(str(valor).strip().casefold().split())

    # Primeira letra Maiúscula
    def _padronizar_nome(self, valor):

        if valor is None:
            return ""

        return " ".join(str(valor).strip().split()).title()

    # verificação de duplicidades
    def _verificar_duplicidades_arquivo(self, dados):
        campos_unicos = {
            "livros": "isbn",
            "autores": "nome",
            "editoras": "nome",
            "generos": "nome",
            "tipos": "nome",
            "leitores": "matricula",
        }

        erros = []

        for entidade, registros in dados.items():
            campo = campos_unicos[entidade]

            valores_encontrados = set()

            for numero_linha, registro in enumerate(registros, start=2):
                valor = registro.get(campo)

                # ISBN vazio não identifica duplicidade.
                if entidade == "livros" and not valor:
                    continue

                chave = self._normalizar_valor(valor)

                if not chave:
                    continue

                if chave in valores_encontrados:
                    erros.append(
                        f"{entidade.capitalize()}, linha {numero_linha}: "
                        f"{campo} duplicado ({valor})."
                    )
                else:
                    valores_encontrados.add(chave)

        return erros

    # Carregar
    def _carregar_chaves_existentes(self):

        livros = LivroRepository().listar()
        autores = AutorRepository().listar()
        editoras = EditoraRepository().listar()
        generos = GeneroRepository().listar()
        tipos = TipoRepository().listar()
        leitores = LeitorRepository().listar()

        return {
            "livros": {
                self._normalizar_valor(livro.isbn) for livro in livros if livro.isbn
            },
            "autores": {self._normalizar_valor(autor.nome) for autor in autores},
            "editoras": {self._normalizar_valor(editora.nome) for editora in editoras},
            "generos": {self._normalizar_valor(genero.nome) for genero in generos},
            "tipos": {self._normalizar_valor(tipo.nome) for tipo in tipos},
            "leitores": {
                self._normalizar_valor(leitor.matricula) for leitor in leitores
            },
        }

    # Filtrar duplicatas
    def _filtrar_duplicados(self, dados):

        existentes = self._carregar_chaves_existentes()

        campos_unicos = {
            "livros": "isbn",
            "autores": "nome",
            "editoras": "nome",
            "generos": "nome",
            "tipos": "nome",
            "leitores": "matricula",
        }

        dados_validos = {}
        duplicados = {}

        for entidade, registros in dados.items():

            campo = campos_unicos[entidade]

            dados_validos[entidade] = []
            duplicados[entidade] = 0

            chaves = existentes[entidade].copy()

            for registro in registros:

                valor = registro.get(campo)

                # ISBN vazio não caracteriza duplicidade.
                if entidade == "livros" and not valor:
                    dados_validos[entidade].append(registro)
                    continue

                chave = self._normalizar_valor(valor)

                if chave and chave in chaves:
                    duplicados[entidade] += 1
                    continue

                if chave:
                    chaves.add(chave)

                dados_validos[entidade].append(registro)

        return dados_validos, duplicados

    # Autor Padrão
    def _garantir_autor_padrao(self):

        repository = AutorRepository()

        nome = self._padronizar_nome("Autor não identificado")

        with repository.db.conectar() as conn:

            registro = conn.execute(
                """
                SELECT id
                FROM autores
                WHERE nome = ? COLLATE NOCASE
                """,
                (nome,),
            ).fetchone()

            if registro:
                return registro[0]

            cursor = conn.execute(
                """
                INSERT INTO autores (nome)
                VALUES (?)
                """,
                (nome,),
            )

            return cursor.lastrowid

    # Importar Autores
    def _importar_autores(self, registros):

        from models.autor import Autor

        repository = AutorRepository()

        resultado = {
            "importados": 0,
            "erros": [],
        }

        for numero_linha, registro in enumerate(registros, start=2):

            try:
                nome = registro.get("nome")

                if not nome or not nome.strip():
                    raise ValueError("Nome do autor não informado.")

                autor = Autor(nome=nome.strip())

                repository.adicionar(autor)

                resultado["importados"] += 1

            except Exception as erro:
                resultado["erros"].append(f"Linha {numero_linha}: {erro}")

        return resultado

    # Importar Editoras
    def _importar_editoras(self, registros):
        from models.editora import Editora

        repository = EditoraRepository()

        resultado = {
            "importados": 0,
            "erros": [],
        }

        for numero_linha, registro in enumerate(registros, start=2):
            try:
                nome = registro.get("nome")

                if not nome or not nome.strip():
                    raise ValueError("Nome da editora não informado.")

                editora = Editora(nome=nome.strip())
                repository.adicionar(editora)

                resultado["importados"] += 1

            except Exception as erro:
                resultado["erros"].append(f"Linha {numero_linha}: {erro}")

        return resultado

    # Importar Leitores
    def _importar_leitores(self, registros):
        from models.leitor import Leitor

        repository = LeitorRepository()

        resultado = {
            "importados": 0,
            "erros": [],
        }

        for numero_linha, registro in enumerate(registros, start=2):
            try:
                nome = registro.get("nome")
                matricula = registro.get("matricula")
                data = registro.get("data")

                if not nome or not nome.strip():
                    raise ValueError("Nome do leitor não informado.")

                if not matricula or not str(matricula).strip():
                    raise ValueError("Matrícula não informada.")

                leitor = Leitor(
                    nome=nome.strip(),
                    matricula=str(matricula).strip(),
                    data=data,
                )

                repository.adicionar(leitor)
                resultado["importados"] += 1

            except Exception as erro:
                resultado["erros"].append(f"Linha {numero_linha}: {erro}")

        return resultado

    # Importar Livros
    def _importar_livros(self, registros):

        from models.livro import Livro

        repository = LivroRepository()

        resultado = {
            "importados": 0,
            "erros": [],
        }

        # Carrega autores e cria mapa nome -> ID.
        autores = AutorRepository().listar()

        mapa_autores = {
            self._normalizar_valor(autor.nome): autor.id for autor in autores
        }

        # Carrega editoras e cria mapa nome -> ID.
        editoras = EditoraRepository().listar()

        mapa_editoras = {
            self._normalizar_valor(editora.nome): editora.id for editora in editoras
        }

        # Carrega gêneros e cria mapa nome -> ID.
        generos = GeneroRepository().listar()

        mapa_generos = {
            self._normalizar_valor(genero.nome): genero.id for genero in generos
        }

        # Carrega tipos e cria mapa nome -> ID.
        tipos = TipoRepository().listar()

        mapa_tipos = {self._normalizar_valor(tipo.nome): tipo.id for tipo in tipos}

        for numero_linha, registro in enumerate(registros, start=2):

            try:
                titulo = registro.get("titulo")

                if not titulo or not str(titulo).strip():
                    raise ValueError("Título do livro não informado.")

                # Localiza autor.
                nome_autor = registro.get("autor")
                id_autor = None

                if nome_autor and str(nome_autor).strip():

                    chave_autor = self._normalizar_valor(nome_autor)
                    id_autor = mapa_autores.get(chave_autor)

                    if id_autor is None:
                        raise ValueError(f"Autor não encontrado: {nome_autor}.")

                # Localiza editora.
                nome_editora = registro.get("editora")
                id_editora = None

                if nome_editora and str(nome_editora).strip():

                    chave_editora = self._normalizar_valor(nome_editora)
                    id_editora = mapa_editoras.get(chave_editora)

                    if id_editora is None:
                        raise ValueError(f"Editora não encontrada: {nome_editora}.")

                # Localiza gênero.
                nome_genero = registro.get("genero")
                id_genero = None

                if nome_genero and str(nome_genero).strip():

                    chave_genero = self._normalizar_valor(nome_genero)
                    id_genero = mapa_generos.get(chave_genero)

                    if id_genero is None:
                        raise ValueError(f"Gênero não encontrado: {nome_genero}.")

                # Localiza tipo.
                nome_tipo = registro.get("tipo")
                id_tipo = None

                if nome_tipo and str(nome_tipo).strip():

                    chave_tipo = self._normalizar_valor(nome_tipo)
                    id_tipo = mapa_tipos.get(chave_tipo)

                    if id_tipo is None:
                        raise ValueError(f"Tipo não encontrado: {nome_tipo}.")

                livro = Livro(
                    titulo=self._padronizar_nome(titulo),
                    id_autor=id_autor,
                    id_editora=id_editora,
                    id_genero=id_genero,
                    id_tipo=id_tipo,
                    isbn=registro.get("isbn") or "",
                    ano=str(registro.get("ano") or ""),
                    codigo=registro.get("codigo") or "",
                    sinopse=registro.get("sinopse") or "",
                )

                repository.adicionar(livro)

                resultado["importados"] += 1

            except Exception as erro:
                resultado["erros"].append(f"Linha {numero_linha}: {erro}")

        return resultado

    # Importar
    def importar(self, caminho, entidade=None):

        # 1. Ler arquivo
        dados = self.ler_arquivo(caminho, entidade)

        # 2. Validar estrutura
        self._validar_estrutura(dados)

        # 3. Validar registros
        dados_validos, erros_validacao = self._validar_registros(dados)

        # 4. Filtrar duplicados
        dados_validos, duplicados = self._filtrar_duplicados(dados_validos)

        # 5. Preparar relatório
        resultado = {
            "importados": {
                "autores": 0,
                "editoras": 0,
                "generos": 0,
                "tipos": 0,
                "leitores": 0,
                "livros": 0,
            },
            "duplicados": {
                "autores": duplicados.get("autores", 0),
                "editoras": duplicados.get("editoras", 0),
                "generos": duplicados.get("generos", 0),
                "tipos": duplicados.get("tipos", 0),
                "leitores": duplicados.get("leitores", 0),
                "livros": duplicados.get("livros", 0),
            },
            "erros": erros_validacao,
            "total_importados": 0,
            "total_duplicados": sum(duplicados.values()),
            "total_erros": len(erros_validacao),
        }

        # 6. Métodos de importação
        metodos = {
            "autores": self._importar_autores,
            "editoras": self._importar_editoras,
            "generos": self._importar_generos,
            "tipos": self._importar_tipos,
            "leitores": self._importar_leitores,
            "livros": self._importar_livros,
        }

        # 7. Ordem controlada
        ordem_importacao = [
            "autores",
            "editoras",
            "generos",
            "tipos",
            "leitores",
            "livros",
        ]

        # 8. Importar entidades
        for entidade_atual in ordem_importacao:

            registros = dados_validos.get(entidade_atual, [])

            if not registros:
                continue

            try:
                metodo = metodos[entidade_atual]
                retorno = metodo(registros)

                resultado["importados"][entidade_atual] = retorno["importados"]

                resultado["erros"].extend(retorno["erros"])

                resultado["total_importados"] += retorno["importados"]
                resultado["total_erros"] += len(retorno["erros"])

            except Exception as erro:

                mensagem = f"Falha ao importar {entidade_atual}: {erro}"

                resultado["erros"].append(mensagem)
                resultado["total_erros"] += 1

                resultado["importados"][entidade_atual] = 0

        return resultado

    # Importar Gêneros
    def _importar_generos(self, registros):

        from models.genero import Genero

        repository = GeneroRepository()

        resultado = {
            "importados": 0,
            "erros": [],
        }

        for numero_linha, registro in enumerate(registros, start=2):

            try:
                nome = registro.get("nome")
                descricao = registro.get("descricao") or ""

                if not nome or not str(nome).strip():
                    raise ValueError("Nome do gênero não informado.")

                genero = Genero(
                    nome=self._padronizar_nome(nome),
                    descricao=str(descricao).strip(),
                )

                repository.adicionar(genero)

                resultado["importados"] += 1

            except Exception as erro:
                resultado["erros"].append(f"Linha {numero_linha}: {erro}")

        return resultado

    # Importar Tipos
    def _importar_tipos(self, registros):

        from models.tipo import Tipo

        repository = TipoRepository()

        resultado = {
            "importados": 0,
            "erros": [],
        }

        for numero_linha, registro in enumerate(registros, start=2):

            try:
                nome = registro.get("nome")

                if not nome or not str(nome).strip():
                    raise ValueError("Nome do tipo não informado.")

                tipo = Tipo(nome=self._padronizar_nome(nome))

                repository.adicionar(tipo)

                resultado["importados"] += 1

            except Exception as erro:
                resultado["erros"].append(f"Linha {numero_linha}: {erro}")

        return resultado
