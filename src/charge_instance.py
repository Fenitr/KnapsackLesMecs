import json
from pathlib import Path
from typing import Any

def charge_instance(chemin_f: str | Path):
    chemin = Path(chemin_f)

    if not chemin.exists():
        raise FileExistsError(f"Fichier introuvable")
    with open(chemin,"r",encoding = "utf-8") as fichier:
        return json.load(fichier)
