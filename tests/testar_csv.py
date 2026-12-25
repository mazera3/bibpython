from pathlib import Path
from services.importacao_service import ImportacaoService

service = ImportacaoService()

caminho = Path(__file__).parent / "arquivos" / "autores.csv"

dados = service.ler_arquivo(caminho, entidade="autores")

print(dados)
