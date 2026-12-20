"""Étape 4 (Embeddings) : chargement du modèle multilingue et vectorisation des chunks."""

from functools import lru_cache
from typing import Dict, List, Tuple

from sentence_transformers import SentenceTransformer

from src.config import EMBEDDING_MODEL_NAME


@lru_cache(maxsize=1)
def get_embedding_model(model_name: str = EMBEDDING_MODEL_NAME) -> SentenceTransformer:
    """Charge et met en cache le modèle SentenceTransformer multilingue.

    Utilise d'abord le cache local pour éviter les requêtes réseau inutiles
    une fois le modèle téléchargé, puis bascule sur le téléchargement si absent.

    Args:
        model_name: Identifiant HuggingFace du modèle d'embedding.

    Returns:
        Instance de SentenceTransformer prête pour l'inférence.
    """
    try:
        return SentenceTransformer(model_name, local_files_only=True)
    except Exception:
        return SentenceTransformer(model_name)


def embed_chunks(
    chunks: List[Dict],
    model: SentenceTransformer | None = None,
) -> Tuple[List[List[float]], int]:
    """Calcule les vecteurs d'embedding normalisés pour une liste de chunks.

    Args:
        chunks: Liste de chunks contenant la clé 'text'.
        model: Modèle déjà chargé (optionnel).

    Returns:
        Tuple (embeddings, dimension) où embeddings est une liste de vecteurs float
        et dimension est la taille de chaque vecteur.
    """
    if not chunks:
        return [], 0

    if model is None:
        model = get_embedding_model()

    texts = [chunk["text"] for chunk in chunks]
    # Normalisation L2 pour que le produit scalaire / distance cosinus soit cohérent
    vectors = model.encode(texts, normalize_embeddings=True, show_progress_bar=False)
    embeddings = vectors.tolist()
    dimension = len(embeddings[0]) if embeddings else 0
    return embeddings, dimension
