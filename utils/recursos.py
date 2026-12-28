import sys
from pathlib import Path


def caminho_recurso(caminho):

    if hasattr(sys, "_MEIPASS"):
        base = Path(sys._MEIPASS)
    else:
        base = Path(__file__).resolve().parent.parent

    return base / caminho
