from database.conexao import BancoDados


class ConfiguracaoRepository:

    def __init__(self):
        self.banco = BancoDados(inicializar=False)

    # BUSCAR CONFIGURAÇÃO
    def obter(self, chave, padrao=None):

        with self.banco.conectar() as conn:

            registro = conn.execute(
                """
                SELECT valor
                FROM configuracoes
                WHERE chave = ?
            """,
                (chave,),
            ).fetchone()

            if registro is None:
                return padrao

            return registro[0]

    # ATUALIZAR CONFIGURAÇÃO
    def atualizar(self, chave, valor):

        with self.banco.conectar() as conn:

            conn.execute(
                """
                INSERT INTO configuracoes (chave, valor)
                VALUES (?, ?)
                ON CONFLICT(chave)
                DO UPDATE SET valor = excluded.valor
            """,
                (chave, str(valor)),
            )

    # OBTER PRAZO DE EMPRÉSTIMO
    def obter_prazo_emprestimo(self):

        valor = self.obter("prazo_emprestimo", "14")

        try:
            prazo = int(valor)
            return prazo if prazo > 0 else 14

        except (TypeError, ValueError):
            return 14

    # ATUALIZAR PRAZO DE EMPRÉSTIMO
    def atualizar_prazo_emprestimo(self, prazo):

        try:
            prazo = int(prazo)
        except (TypeError, ValueError):
            raise ValueError("O prazo deve ser um número inteiro.")

        if prazo <= 0:
            raise ValueError("O prazo deve ser maior que zero.")

        self.atualizar("prazo_emprestimo", prazo)

        # ATUALIZAR VÁRIAS CONFIGURAÇÕES

    def atualizar_varias(self, configuracoes):

        with self.banco.conectar() as conn:

            conn.executemany(
                """
                INSERT INTO configuracoes (chave, valor)
                VALUES (?, ?)
                ON CONFLICT(chave)
                DO UPDATE SET valor = excluded.valor
                """,
                [(chave, str(valor)) for chave, valor in configuracoes.items()],
            )
