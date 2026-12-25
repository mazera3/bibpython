from services.importacao_service import ImportacaoService
from repositories.autor_repository import AutorRepository

service = ImportacaoService()

autor_id = service._garantir_autor_padrao()

print("ID do autor padrão:", autor_id)

autores = AutorRepository().listar()

for autor in autores:
    if autor.id == 1:
        print("Autor:", autor.nome)
