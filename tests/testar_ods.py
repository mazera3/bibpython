from pathlib import Path
from services.importacao_service import ImportacaoService

service = ImportacaoService()

caminho = Path(__file__).parent / "arquivos" / "autores.ods"

dados = service.ler_arquivo(caminho)

print(dados)
