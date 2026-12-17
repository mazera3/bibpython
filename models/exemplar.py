# models/exemplar.py
class Exemplar:

    def __init__(
        self,
        livro_id,
        tombo,
        status="Disponível",
        id=None,
        livro_titulo="",
    ):

        self.id = id
        self.livro_id = livro_id
        self.tombo = tombo
        self.status = status
        self.livro_titulo = livro_titulo
