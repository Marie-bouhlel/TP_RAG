"""Étape 8 (Answer Generation) : génération de la réponse via Groq API et citations."""

import os
from typing import Dict, List

from dotenv import load_dotenv
from groq import Groq

from src.config import (
    DEFAULT_TOP_K,
    INSUFFICIENT_INFO_MSG,
    LLM_MAX_TOKENS,
    LLM_MODEL_NAME,
    LLM_TEMPERATURE,
    SCORE_THRESHOLD,
)
from src.prompt_builder import SYSTEM_PROMPT, build_prompt
from src.retriever import retrieve


def _extract_unique_sources(chunks: List[Dict]) -> List[Dict]:
    """Extrait la liste dédupliquée des sources (document + page) par ordre d'apparition."""
    seen = set()
    sources = []
    for chunk in chunks:
        key = (chunk["source"], int(chunk["page"]))
        if key not in seen:
            seen.add(key)
            sources.append(
                {
                    "source": chunk["source"],
                    "page": int(chunk["page"]),
                    "score": chunk["score"],
                }
            )
    return sources


def generate_answer(
    question: str,
    chunks: List[Dict] | None = None,
    k: int = DEFAULT_TOP_K,
    score_threshold: float = SCORE_THRESHOLD,
    history: List[Dict] | None = None,
) -> Dict:
    """Génère une réponse sourcée à partir du corpus via le LLM Groq.

    Applique un double garde-fou pour les questions hors corpus :
    1. Seuil minimal de similarité cosinus (`score_threshold`).
    2. Consigne stricte dans le prompt imposant de répondre
       "Information insuffisante dans le corpus" si le contexte ne suffit pas.

    Args:
        question: Question posée par l'utilisateur.
        chunks: Chunks optionnels déjà récupérés (sinon appelle retrieve()).
        k: Nombre de chunks à récupérer si chunks est None.
        score_threshold: Score minimal de similarité cosinus accepté.

    Returns:
        Dictionnaire contenant :
        - answer (str) : réponse générée ou message d'information insuffisante
        - sources (list[dict]) : sources (document + page) citées
        - chunks (list[dict]) : tous les chunks Top-k récupérés (pour le mode diagnostic)
        - insufficient (bool) : True si la question est considérée hors corpus
    """
    load_dotenv()

    if chunks is None:
        chunks = retrieve(question, k=k)

    # Garde-fou 1 : aucun chunk ou meilleur score inférieur au seuil
    relevant_chunks = [c for c in chunks if c["score"] >= score_threshold]
    if not relevant_chunks:
        return {
            "answer": INSUFFICIENT_INFO_MSG,
            "sources": [],
            "chunks": chunks,
            "insufficient": True,
        }

    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if not api_key or api_key == "votre_cle_api_groq_ici":
        raise EnvironmentError(
            "Clé GROQ_API_KEY absente ou non configurée. "
            "Copiez .env.example vers .env et renseignez votre clé API Groq."
        )

    user_prompt = build_prompt(question, relevant_chunks, history=history)
    client = Groq(api_key=api_key)
    response = client.chat.completions.create(
        model=LLM_MODEL_NAME,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        temperature=LLM_TEMPERATURE,
        max_tokens=LLM_MAX_TOKENS,
    )

    answer_text = (response.choices[0].message.content or "").strip()

    # Garde-fou 2 : si le LLM indique que l'information est insuffisante, ne pas inventer de sources
    normalized = answer_text.lower().strip(" .!\"'")
    if normalized.startswith(INSUFFICIENT_INFO_MSG.lower()):
        return {
            "answer": INSUFFICIENT_INFO_MSG,
            "sources": [],
            "chunks": chunks,
            "insufficient": True,
        }

    sources = _extract_unique_sources(relevant_chunks)
    return {
        "answer": answer_text,
        "sources": sources,
        "chunks": chunks,
        "insufficient": False,
    }
