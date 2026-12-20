"""Étape 1 (Loading) : chargement de la liste des documents PDF du corpus."""

from pathlib import Path
from typing import Dict, List

from src.config import DATA_DIR


def load_documents(data_dir: str | Path = DATA_DIR) -> List[Dict]:
    """Parcourt le dossier de données et retourne les métadonnées des fichiers PDF trouvés.

    Args:
        data_dir: Chemin vers le dossier contenant les documents PDF.

    Returns:
        Liste de dictionnaires contenant le nom du fichier, son chemin et sa taille en octets.
    """
    folder = Path(data_dir)
    if not folder.exists():
        raise FileNotFoundError(f"Le dossier de données est introuvable : {folder}")

    pdf_files = sorted(folder.glob("*.pdf"))
    if not pdf_files:
        raise FileNotFoundError(f"Aucun fichier PDF trouvé dans : {folder}")

    documents: List[Dict] = []
    for pdf_path in pdf_files:
        documents.append(
            {
                "source": pdf_path.name,
                "path": str(pdf_path),
                "size_bytes": pdf_path.stat().st_size,
            }
        )

    return documents
