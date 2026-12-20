"""Étape 3 (Chunking) : découpage des pages extraites en segments avec métadonnées."""

from typing import Dict, List

from langchain_text_splitters import RecursiveCharacterTextSplitter

from src.config import CHUNK_OVERLAP, CHUNK_SIZE


def split_documents(
    pages: List[Dict],
    chunk_size: int = CHUNK_SIZE,
    chunk_overlap: int = CHUNK_OVERLAP,
) -> List[Dict]:
    """Découpe chaque page en chunks de texte et associe les métadonnées requises.

    Args:
        pages: Liste de pages extraites par extract_text().
        chunk_size: Taille maximale d'un chunk (en caractères).
        chunk_overlap: Recouvrement entre deux chunks successifs (en caractères).

    Returns:
        Liste de chunks avec métadonnées :
        [{"chunk_id": str, "source": str, "page": int, "text": str}, ...]
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    chunks: List[Dict] = []
    for page_data in pages:
        source = page_data["source"]
        page_num = page_data["page"]
        page_text = page_data["text"]

        pieces = splitter.split_text(page_text)
        for idx, piece in enumerate(pieces, start=1):
            piece_clean = piece.strip()
            if not piece_clean:
                continue

            chunk_id = f"{source}::p{page_num}::c{idx}"
            chunks.append(
                {
                    "chunk_id": chunk_id,
                    "source": source,
                    "page": page_num,
                    "text": piece_clean,
                }
            )

    return chunks
