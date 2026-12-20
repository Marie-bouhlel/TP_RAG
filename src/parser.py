"""Étape 2 (Parsing & Preprocessing) : extraction et nettoyage du texte des PDF avec PyMuPDF."""

import re
from typing import Dict, List

import pymupdf  # PyMuPDF


def clean_text(text: str) -> str:
    """Nettoie le texte brut extrait d'une page PDF.

    - Remplace les espaces insécables et caractères invisibles.
    - Normalise les retours à la ligne et supprime les espaces superflus.

    Args:
        text: Texte brut extrait d'une page.

    Returns:
        Texte nettoyé et prêt pour le découpage en chunks.
    """
    if not text:
        return ""

    # Remplacement des espaces insécables et caractères de contrôle courants
    text = text.replace("\xa0", " ").replace("\u202f", " ")
    text = re.sub(r"[\u200b\u200e\u200f\ufeff]", "", text)

    # Normalisation des fins de ligne
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # Réduction des espaces multiples sur une même ligne
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in text.split("\n")]
    text = "\n".join(lines)

    # Réduction des sauts de ligne consécutifs (> 2) à un double saut de ligne
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def extract_text(documents: List[Dict]) -> List[Dict]:
    """Extrait et nettoie le texte page par page à partir des documents chargés.

    Args:
        documents: Liste de dictionnaires retournée par load_documents().

    Returns:
        Liste de dictionnaires par page non vide :
        [{"source": str, "page": int, "total_pages": int, "text": str}, ...]
    """
    extracted_pages: List[Dict] = []

    for doc_info in documents:
        pdf_path = doc_info["path"]
        source_name = doc_info["source"]

        with pymupdf.open(pdf_path) as pdf:
            total_pages = len(pdf)
            for page_index in range(total_pages):
                raw_text = pdf[page_index].get_text("text")
                cleaned = clean_text(raw_text)

                # Ignore les pages sans texte extractible (ex. pages contenant uniquement une carte)
                if not cleaned:
                    continue

                extracted_pages.append(
                    {
                        "source": source_name,
                        "page": page_index + 1,  # Numérotation humaine (1..N)
                        "total_pages": total_pages,
                        "text": cleaned,
                    }
                )

    return extracted_pages
