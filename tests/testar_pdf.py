from repositories.livro_repository import LivroRepository
from services.relatorio_pdf import RelatorioPDF

repository = LivroRepository()

estatisticas = repository.obter_estatisticas()
livros = repository.listar()

RelatorioPDF.gerar("relatorio_teste.pdf", estatisticas, livros)

print("PDF gerado com sucesso!")
