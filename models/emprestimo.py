# models/emprestimo.py
class Emprestimo:

    def __init__(
        self,
        livro_id,
        leitor_id,
        data_emprestimo,
        data_prevista,
        data_devolucao=None,
        id=None,
        livro_titulo="",
        livro_autor="",
        leitor_nome="",
        leitor_matricula="",
        exemplar_id=None,
        tombo="",
    ):

        self.id = id
        self.livro_id = livro_id
        self.leitor_id = leitor_id
        self.exemplar_id = exemplar_id
        self.tombo = tombo
        self.data_emprestimo = data_emprestimo
        self.data_prevista = data_prevista
        self.data_devolucao = data_devolucao

        # Informações complementares
        self.livro_titulo = livro_titulo
        self.livro_autor = livro_autor
        self.leitor_nome = leitor_nome
        self.leitor_matricula = leitor_matricula

    @property
    def ativo(self):
        return self.data_devolucao is None

    @property
    def atrasado(self):

        if not self.ativo:
            return False

        from datetime import date

        return date.fromisoformat(self.data_prevista) < date.today()
