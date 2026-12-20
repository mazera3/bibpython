class Livro:

    def __init__(
        self,
        titulo,
        id_autor,
        id_editora=None,
        isbn="",
        ano="",
        codigo="",
        sinopse="",
        status="Disponível",
        id=None,
        autor_nome="",
        editora_nome="",
        id_genero=None,
        id_tipo=None,
        genero_nome="",
        tipo_nome="",
    ):

        self.id = id
        self.titulo = titulo
        self.id_autor = id_autor
        self.id_editora = id_editora
        self.isbn = isbn
        self.ano = ano
        self.codigo = codigo
        self.sinopse = sinopse
        self.status = status

        # Relacionamentos
        self.id_genero = id_genero
        self.id_tipo = id_tipo

        # Nomes utilizados na apresentação
        self.autor_nome = autor_nome
        self.editora_nome = editora_nome
        self.genero_nome = genero_nome
        self.tipo_nome = tipo_nome
