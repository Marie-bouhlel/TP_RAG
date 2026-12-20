"""Étape 6 (Retrieval) : recherche vectorielle Top-k avec scores de similarité cosinus."""

from pathlib import Path
from typing import Dict, List

import chromadb

from src.config import CHROMA_DIR, COLLECTION_NAME, DEFAULT_TOP_K
from src.embedder import get_embedding_model


def retrieve(
    question: str,
    k: int = DEFAULT_TOP_K,
    persist_dir: str | Path = CHROMA_DIR,
    collection_name: str = COLLECTION_NAME,
) -> List[Dict]:
    """Recherche les k chunks les plus proches sémantiquement de la question.

    Args:
        question: Question posée par l'utilisateur.
        k: Nombre maximal de chunks à retourner (Top-k).
        persist_dir: Dossier de la base ChromaDB persistante.
        collection_name: Nom de la collection ChromaDB.

    Returns:
        Liste de dictionnaires triée par score décroissant :
        [{"chunk_id": str, "source": str, "page": int, "score": float, "text": str}, ...]
    """
    if not question or not question.strip():
        return []

    persist_path = Path(persist_dir)
    if not persist_path.exists():
        raise RuntimeError(
            f"Base vectorielle introuvable ({persist_path}). "
            "Exécutez d'abord l'indexation : python -m src.indexer"
        )

    client = chromadb.PersistentClient(path=str(persist_path))
    existing = [col.name for col in client.list_collections()]
    if collection_name not in existing:
        raise RuntimeError(
            f"Collection '{collection_name}' absente de ChromaDB. "
            "Exécutez d'abord l'indexation : python -m src.indexer"
        )

    collection = client.get_collection(name=collection_name)
    total_count = collection.count()
    if total_count == 0:
        return []

    model = get_embedding_model()
    query_vector = model.encode(
        [question.strip()], normalize_embeddings=True, show_progress_bar=False
    ).tolist()

    n_results = max(1, min(k, total_count))
    results = collection.query(
        query_embeddings=query_vector,
        n_results=n_results,
        include=["documents", "metadatas", "distances"],
    )

    retrieved: List[Dict] = []
    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]

    for doc_text, meta, distance in zip(documents, metadatas, distances):
        # ChromaDB avec hnsw:space="cosine" retourne la distance cosinus (1 - similarité)
        similarity_score = round(1.0 - float(distance), 4)
        retrieved.append(
            {
                "chunk_id": meta.get("chunk_id", ""),
                "source": meta.get("source", "inconnu"),
                "page": int(meta.get("page", 0)),
                "score": similarity_score,
                "text": doc_text,
            }
        )

    retrieved.sort(key=lambda item: item["score"], reverse=True)
    return retrieved
