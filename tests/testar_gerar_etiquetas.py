import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from repositories.exemplar_repository import ExemplarRepository
from services.relatorio_pdf import RelatorioPDF

repo = ExemplarRepository()

exemplares = repo.buscar_por_intervalo("1A001", "1A008")

if exemplares:
    RelatorioPDF.gerar_etiquetas(
        "etiquetas_teste.pdf",
        exemplares,
    )

    print("PDF de etiquetas gerado com sucesso!")
    print(f"Total de etiquetas: {len(exemplares)}")
else:
    print("Nenhum exemplar encontrado.")
