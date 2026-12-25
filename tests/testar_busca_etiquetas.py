#
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from repositories.exemplar_repository import ExemplarRepository

repo = ExemplarRepository()

# Teste 1: Lista de tombos
tombos = ["1A001", "1A002"]

resultado = repo.buscar_varios_por_tombo(tombos)

print("\nTESTE DE LISTA")
for exemplar in resultado:
    print(exemplar)

# Teste 2: Intervalo
resultado = repo.buscar_por_intervalo("1A001", "1A010")

print("\nTESTE DE INTERVALO")
for exemplar in resultado:
    print(exemplar)

# Teste 3: Intervalo inválido
try:
    repo.buscar_por_intervalo("1A001", "2B010")
except ValueError as erro:
    print("\nVALIDAÇÃO:", erro)
