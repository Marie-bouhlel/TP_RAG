"""Étape 7 (Context Augmentation) : construction du prompt avec contexte et sources."""

from typing import Dict, List

from src.config import INSUFFICIENT_INFO_MSG

SYSTEM_PROMPT = (
    "Tu es un assistant de voyage spécialisé sur le tourisme en Tunisie "
    "(avec un focus sur Hammamet, Nabeul et le Cap Bon). "
    "Tu dois répondre UNIQUEMENT à partir des extraits documentaires fournis dans le contexte.\n"
    "Règles strictes :\n"
    "1. N'invente aucune information et n'utilise pas de connaissances externes au contexte.\n"
    "2. Cite systématiquement tes sources dans la réponse sous la forme [NomDuDocument.pdf, p. X].\n"
    f"3. Si le contexte ne contient pas les éléments nécessaires pour répondre à la question, "
    f'réponds exactement : "{INSUFFICIENT_INFO_MSG}" sans inventer de sources.\n'
    "4. Organise la reponse clairement : commence par la reponse directe, puis ajoute de courts paragraphes ou des puces si utile. "
    "Utilise des mots simples et reponds dans la langue de la question. "
    "Pour une reponse utile, termine par une ligne technique exacte : <!--SUGGESTIONS:[\"question 1\",\"question 2\"]-->. "
    "Ne redige pas de section de suggestions visible. Chaque question suggeree doit etre repondable directement a partir des extraits fournis, pas seulement du sujet general. "
    "N invente aucun lieu, service, prix ou fait dans les suggestions. Si la reponse est insuffisante, ne produis pas de suggestions."
    "Les suggestions doivent etre courtes, precises et liees aux informations disponibles dans le corpus."
)

PROMPT_TEMPLATE = """Historique recent :
{history}

Contexte documentaire extrait du corpus :
{context}

Question de l'utilisateur :
{question}

Consigne : Comprends les formulations courtes et les fautes de frappe avec l historique. Reponds clairement et directement, avec de courts paragraphes ou des puces si utile. Cite les sources dans le texte au format [document, p. page]. Utilise l historique pour comprendre les suivis, sans en tirer de nouveaux faits. Pour une reponse utile, termine par une ligne technique exacte au format <!--SUGGESTIONS:["question 1","question 2"]--> avec deux questions de suivi dont les reponses figurent explicitement dans les extraits fournis. Ne suggere jamais une question sur un lieu, commerce ou detail absent des extraits. Si le contexte est insuffisant, reponds exactement "{insufficient_msg}" sans suggestions."""


def build_prompt(question: str, chunks: List[Dict], history: List[Dict] | None = None) -> str:
    """Construit le prompt utilisateur enrichi par les passages récupérés.

    Args:
        question: Question de l'utilisateur.
        chunks: Liste de chunks retournés par retrieve().

    Returns:
        Prompt complet prêt à être envoyé au LLM.
    """
    if not chunks:
        context_block = "(Aucun passage pertinent trouvé dans le corpus.)"
    else:
        formatted_blocks = []
        for idx, chunk in enumerate(chunks, start=1):
            header = (
                f"[Extrait {idx} | Source : {chunk['source']}, "
                f"p. {chunk['page']} | Score : {chunk['score']:.4f}]"
            )
            formatted_blocks.append(f"{header}\n{chunk['text']}")
        context_block = "\n\n---\n\n".join(formatted_blocks)

    history = history or []
    history_text = "\n".join(
        f"{item.get('role', 'user')}: {item.get('content', '')}"
        for item in history[-8:] if item.get("content")
    ) or "(Debut de la conversation.)"

    return PROMPT_TEMPLATE.format(
        history=history_text,
        context=context_block,
        question=question.strip(),
        insufficient_msg=INSUFFICIENT_INFO_MSG,
    )
