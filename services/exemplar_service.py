# services/exemplar_service.py
from database.conexao import BancoDados
from models.exemplar import Exemplar


class ExemplarService:

    def __init__(self):

        self.banco = BancoDados(inicializar=False)

    def adicionar_exemplares(self, livro_id, quantidade):

        if (
            not isinstance(quantidade, int)
            or isinstance(quantidade, bool)
            or quantidade <= 0
        ):
            raise ValueError("A quantidade deve ser um número inteiro positivo.")

        exemplares_criados = []

        with self.banco.conectar() as conn:

            # Inicia uma transação com bloqueio de escrita.
            # Evita que duas operações gerem a mesma sequência.
            conn.execute("BEGIN IMMEDIATE")

            # Localiza o livro e seu código
            registro = conn.execute(
                """
                SELECT id, codigo
                FROM livros
                WHERE id = ?
                """,
                (livro_id,),
            ).fetchone()

            if registro is None:
                raise ValueError("Livro não encontrado.")

            codigo = (registro[1] or "").strip().upper()

            if not codigo:
                raise ValueError("O livro não possui código de localização.")

            # Descobre o maior número de tombo já utilizado
            resultado = conn.execute(
                """
                SELECT MAX(
                    CAST(
                        SUBSTR(tombo, LENGTH(?) + 1)
                        AS INTEGER
                    )
                )
                FROM exemplares
                WHERE SUBSTR(tombo, 1, LENGTH(?)) = ?
                """,
                (codigo, codigo, codigo),
            ).fetchone()

            ultimo_numero = resultado[0] or 0

            # Gera e cadastra os novos exemplares
            for numero in range(ultimo_numero + 1, ultimo_numero + quantidade + 1):

                tombo = f"{codigo}{numero:03d}"

                cursor = conn.execute(
                    """
                    INSERT INTO exemplares (
                        livro_id,
                        tombo,
                        status
                    )
                    VALUES (?, ?, 'Disponível')
                    """,
                    (livro_id, tombo),
                )

                exemplar = Exemplar(
                    id=cursor.lastrowid,
                    livro_id=livro_id,
                    tombo=tombo,
                    status="Disponível",
                )

                exemplares_criados.append(exemplar)

        return exemplares_criados

    # Buscar exemplares por intervalo
    def buscar_por_intervalo(self, inicial, final):

        import re

        inicial = str(inicial).strip().upper()
        final = str(final).strip().upper()

        padrao = r"^(.+?)(\d{3})$"

        resultado_inicial = re.fullmatch(padrao, inicial)
        resultado_final = re.fullmatch(padrao, final)

        if not resultado_inicial or not resultado_final:
            raise ValueError("Os tombos devem seguir o formato código + três dígitos.")

        codigo_inicial = resultado_inicial.group(1)
        codigo_final = resultado_final.group(1)

        if codigo_inicial != codigo_final:
            raise ValueError("O intervalo deve pertencer ao mesmo código de livro.")

        if inicial > final:
            raise ValueError("O tombo inicial não pode ser maior que o tombo final.")

        with self.banco.conectar() as conn:

            registros = conn.execute(
                """
                SELECT
                    e.id,
                    e.livro_id,
                    e.tombo,
                    e.status,
                    l.titulo AS livro_titulo,
                    a.nome AS autor_nome

                FROM exemplares e

                INNER JOIN livros l
                    ON l.id = e.livro_id

                INNER JOIN autores a
                    ON a.id = l.id_autor

                WHERE e.tombo BETWEEN ? AND ?

                ORDER BY e.tombo
            """,
                (inicial, final),
            ).fetchall()

            return [
                {
                    "id": r[0],
                    "livro_id": r[1],
                    "tombo": r[2],
                    "status": r[3],
                    "livro_titulo": r[4],
                    "autor_nome": r[5],
                }
                for r in registros
            ]
