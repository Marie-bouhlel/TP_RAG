"""Étape 5 (Indexing) : stockage persistant des vecteurs et métadonnées dans ChromaDB."""

from pathlib import Path
from typing import Dict, List

import chromadb

from src.chunker import split_documents
from src.config import CHROMA_DIR, COLLECTION_NAME, DISTANCE_METRIC
from src.embedder import embed_chunks, get_embedding_model
from src.loader import load_documents
from src.parser import extract_text


def build_index(
    chunks: List[Dict] | None = None,
    persist_dir: str | Path = CHROMA_DIR,
    collection_name: str = COLLECTION_NAME,
    reset: bool = True,
) -> Dict:
    """Construit l'index vectoriel persistant dans ChromaDB (similarité cosinus).

    Si `chunks` vaut None, exécute automatiquement load_documents -> extract_text -> split_documents.
    Affiche le nombre de vecteurs indexés et la dimension des embeddings.

    Args:
        chunks: Liste optionnelle de chunks prêts à être indexés.
        persist_dir: Dossier de persistance de la base ChromaDB.
        collection_name: Nom de la collection ChromaDB.
        reset: Si True, recrée la collection proprement pour éviter les doublons.

    Returns:
        Dictionnaire récapitulatif (num_vectors, dimension, collection_name, persist_dir).
    """
    if chunks is None:
        documents = load_documents()
        pages = extract_text(documents)
        chunks = split_documents(pages)

    if not chunks:
        raise ValueError("Aucun chunk à indexer.")

    model = get_embedding_model()
    embeddings, dimension = embed_chunks(chunks, model=model)

    persist_path = Path(persist_dir)
    persist_path.mkdir(parents=True, exist_ok=True)
    client = chromadb.PersistentClient(path=str(persist_path))

    if reset:
        existing = [col.name for col in client.list_collections()]
        if collection_name in existing:
            client.delete_collection(name=collection_name)

    collection = client.get_or_create_collection(
        name=collection_name,
        metadata={"hnsw:space": DISTANCE_METRIC},
    )

    ids = [chunk["chunk_id"] for chunk in chunks]
    documents_text = [chunk["text"] for chunk in chunks]
    metadatas = [
        {
            "source": chunk["source"],
            "page": int(chunk["page"]),
            "chunk_id": chunk["chunk_id"],
        }
        for chunk in chunks
    ]

    collection.add(
        ids=ids,
        embeddings=embeddings,
        documents=documents_text,
        metadatas=metadatas,
    )

    num_vectors = collection.count()
    print(f"[Indexing] Nombre de vecteurs indexés : {num_vectors} | Dimension : {dimension}")

    return {
        "num_vectors": num_vectors,
        "dimension": dimension,
        "collection_name": collection_name,
        "persist_dir": str(persist_path),
    }


if __name__ == "__main__":
    build_index()
