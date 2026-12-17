# models/livro.py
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

        # Nomes utilizados na apresentação
        self.autor_nome = autor_nome
        self.editora_nome = editora_nome
