class Leitor:

    def __init__(
        self,
        nome,
        matricula,
        data="",
        sexo="",
        telefone="",
        email="",
        tipo_leitor="",
        id=None,
    ):

        self.id = id
        self.nome = nome
        self.matricula = matricula
        self.data = data
        self.sexo = sexo
        self.telefone = telefone
        self.email = email
        self.tipo_leitor = tipo_leitor
