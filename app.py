"""Interface Streamlit pour l'assistant touristique RAG (Tunisie / Hammamet / Nabeul / Cap Bon)."""

import json
import re
import sys
from pathlib import Path

import streamlit as st

# Permet l'import de `src` quelle que soit la façon dont Streamlit est lancé
ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.config import (
    CHROMA_DIR,
    DEFAULT_TOP_K,
    EMBEDDING_MODEL_NAME,
    LLM_MODEL_NAME,
    SCORE_THRESHOLD,
)
from src.generator import generate_answer
from src.indexer import build_index
from src.image_search import find_destination_image
from src.retriever import retrieve

st.set_page_config(
    page_title="Votre guide de voyage en Tunisie",
    layout="wide",
)

st.title("Votre guide de voyage en Tunisie")
st.markdown(
    "Bienvenue ! Posez vos questions sur **Hammamet, Nabeul, Sousse et le Cap Bon**. "
    "Je peux vous renseigner sur les lieux à visiter, les activités, les transports, "
    "les hébergements, les formalités et les conseils pratiques."
)
st.caption("Exemples : \u00ab Que visiter \u00e0 Sousse ? \u00bb, \u00ab Comment aller de Nabeul \u00e0 Hammamet ? \u00bb ou \u00ab Quelles formalit\u00e9s pour voyager en Tunisie ? \u00bb")

if "messages" not in st.session_state:
    st.session_state.messages = []

# Barre latérale : paramètres et mode diagnostic
with st.sidebar:
    st.header("Réglages avancés")
    diagnostic_mode = st.checkbox(
        "Mode diagnostic (chunks Top-k, scores et sources)",
        value=False,
    )
    top_k = st.slider("Nombre de passages récupérés (Top-k)", min_value=1, max_value=15, value=DEFAULT_TOP_K)
    score_threshold = st.slider(
        "Seuil minimal de similarité cosinus",
        min_value=0.0,
        max_value=0.9,
        value=SCORE_THRESHOLD,
        step=0.05,
    )

    st.divider()
    st.subheader("Base vectorielle")
    index_exists = CHROMA_DIR.exists() and any(CHROMA_DIR.iterdir())
    if index_exists:
        st.success("Index ChromaDB prêt.")
    else:
        st.warning("Index ChromaDB absent. Lancez l'ingestion ci-dessous.")

    if st.button("Reconstruire l'index (Ingestion)", use_container_width=True):
        with st.spinner("Chargement, découpage et indexation des PDF..."):
            stats = build_index(reset=True)
        st.success(
            f"Index reconstruit : {stats['num_vectors']} vecteurs "
            f"(dimension {stats['dimension']})."
        )

    if st.button("Effacer l'historique de conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.divider()
    st.markdown(
        f"**Modèle d'embedding :** `{EMBEDDING_MODEL_NAME.split('/')[-1]}`  \n"
        f"**LLM (Groq) :** `{LLM_MODEL_NAME}`"
    )


SOURCE_LINKS = {
    "France_Diplomatie_Tunisie.pdf": ("Conseils aux voyageurs â€” Tunisie (France Diplomatie)", "https://www.diplomatie.gouv.fr/fr/conseils-aux-voyageurs/conseils-par-pays-destination/tunisie/"),
    "Wikivoyage_Hammamet.pdf": ("Guide de Hammamet (Wikivoyage)", "https://fr.wikivoyage.org/wiki/Hammamet"),
    "Wikivoyage_Nabeul.pdf": ("Guide de Nabeul (Wikivoyage)", "https://fr.wikivoyage.org/wiki/Nabeul"),
    "Wikivoyage_Sousse.pdf": ("Guide de Sousse (Wikivoyage)", "https://fr.wikivoyage.org/wiki/Sousse"),
}


def _render_followup_buttons(msg: dict, message_index: int, total_messages: int) -> None:
    """Affiche les questions proposées comme boutons cliquables sous le dernier échange."""
    suggestions = msg.get("suggestions") or []
    if not suggestions or message_index != total_messages - 1:
        return
    st.caption("Questions suggérées")
    buttons = st.columns(len(suggestions))
    for index, suggestion in enumerate(suggestions):
        if buttons[index].button(suggestion, key=f"followup-{message_index}-{index}"):
            st.session_state.pending_question = suggestion
            st.rerun()


def _parse_followups(answer: str) -> tuple[str, list[str]]:
    """Retire le marqueur interne et renvoie les suggestions à afficher."""
    match = re.search(r"<!--SUGGESTIONS:(\[.*?\])-->", answer, flags=re.DOTALL)
    if not match:
        return answer.strip(), []
    try:
        suggestions = json.loads(match.group(1))
    except json.JSONDecodeError:
        suggestions = []
    suggestions = [item.strip() for item in suggestions if isinstance(item, str) and item.strip()][:2]
    clean_answer = (answer[:match.start()] + answer[match.end():]).strip()
    if clean_answer.lower().startswith("information insuffisante dans le corpus"):
        suggestions = []
    return clean_answer, suggestions


def _render_sources_and_diagnostics(msg: dict, show_diagnostics: bool, message_index: int = 0) -> None:
    """Affiche les sources citées et, si activé, le mode diagnostic pour un message."""
    sources = msg.get("sources") or []
    if sources:
        with st.expander("Sources et liens", expanded=True):
            st.caption("Documents utilisés pour préparer cette réponse.")
            for src in sources:
                title, url = SOURCE_LINKS.get(src["source"], (src["source"], "https://www.google.com/search?q=" + src["source"]))
                st.markdown(f"**{title}** · Passage du PDF : page **{src['page']}**")
                st.link_button("Ouvrir la source en ligne", url, key=f"source-{message_index}-{src['source']}-{src['page']}")

    chunks = msg.get("chunks") or []
    if show_diagnostics and chunks:
        with st.expander("🔍 Mode diagnostic — Chunks Top-k récupérés", expanded=True):
            for idx, chunk in enumerate(chunks, start=1):
                st.markdown(
                    f"**#{idx}** | `{chunk['source']}` (p. {chunk['page']}) | "
                    f"Score cosinus : `{chunk['score']:.4f}` | ID : `{chunk['chunk_id']}`"
                )
                st.text(chunk["text"])
                if idx < len(chunks):
                    st.divider()


# Affichage de l'historique conservé dans st.session_state
for message_index, message in enumerate(st.session_state.messages):
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message["role"] == "assistant":
            image = message.get("image")
            if image:
                st.image(image["url"], caption=f"{image['title']} · {image['author']} · {image['license']} · Wikimedia Commons")
                st.markdown(f"[Voir la fiche et les conditions de réutilisation sur Wikimedia Commons]({image['page_url']})")
            _render_sources_and_diagnostics(message, diagnostic_mode, message_index)
            _render_followup_buttons(message, message_index, len(st.session_state.messages))

typed_question = st.chat_input("Posez une question sur les visites, les transports ou votre séjour...")
question = st.session_state.pop("pending_question", None) or typed_question
if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        try:
            # Garder assez d'échanges pour interpréter les questions de suivi.
            conversation_history = st.session_state.messages[:-1][-8:]
            retrieval_query = "\n".join(
                [item["content"] for item in conversation_history if item["role"] == "user"][-2:]
                + [question]
            )
            with st.spinner("Recherche documentaire et génération de la réponse..."):
                retrieved_chunks = retrieve(retrieval_query, k=top_k)
                result = generate_answer(
                    question=question,
                    chunks=retrieved_chunks,
                    k=top_k,
                    score_threshold=score_threshold,
                    history=conversation_history,
                )

            answer_text, followup_suggestions = _parse_followups(result["answer"])
            image = None
            if not answer_text.lower().startswith("information insuffisante dans le corpus"):
                image = find_destination_image(retrieval_query)
            st.markdown(answer_text)
            if image:
                st.image(image["url"], caption=f"{image['title']} · {image['author']} · {image['license']} · Wikimedia Commons")
                st.markdown(f"[Voir la fiche et les conditions de réutilisation sur Wikimedia Commons]({image['page_url']})")

            assistant_record = {
                "role": "assistant",
                "content": answer_text,
                "sources": result["sources"],
                "chunks": result["chunks"],
                "suggestions": followup_suggestions,
                "image": image,
            }
            _render_sources_and_diagnostics(assistant_record, diagnostic_mode, len(st.session_state.messages))
            st.session_state.messages.append(assistant_record)
            _render_followup_buttons(assistant_record, len(st.session_state.messages) - 1, len(st.session_state.messages))

        except Exception as exc:
            error_msg = f"Erreur lors du traitement : {exc}"
            st.error(error_msg)
            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": error_msg,
                    "sources": [],
                    "chunks": [],
                }
            )

