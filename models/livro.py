class Livro:

    def __init__(
        self,
        titulo,
        autor,
        isbn="",
        ano="",
        status="Disponível",
        id=None
    ):

        self.id = id
        self.titulo = titulo
        self.autor = autor
        self.isbn = isbn
        self.ano = ano
        self.status = status