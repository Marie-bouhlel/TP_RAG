"""Script de démonstration complète du pipeline RAG (pour vérification et captures d'écran).

Exécute chaque étape dans l'ordre :
1. Loading (load_documents)
2. Parsing & Preprocessing (extract_text, clean_text)
3. Chunking (split_documents)
4. Embeddings & Indexing (get_embedding_model, embed_chunks, build_index)
5. Retrieval (retrieve)
6. Context Augmentation (build_prompt)
7. Answer Generation (generate_answer), si GROQ_API_KEY est configurée dans .env
"""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.chunker import split_documents
from src.config import CHUNK_OVERLAP, CHUNK_SIZE, DEFAULT_TOP_K, SCORE_THRESHOLD
from src.embedder import embed_chunks, get_embedding_model
from src.generator import generate_answer
from src.indexer import build_index
from src.loader import load_documents
from src.parser import clean_text, extract_text
from src.prompt_builder import build_prompt
from src.retriever import retrieve


def main() -> None:
    load_dotenv()

    print("=" * 80)
    print("ÉTAPE 1 — LOADING (load_documents)")
    print("=" * 80)
    documents = load_documents()
    print(f"Nombre de documents PDF chargés : {len(documents)}")
    for doc in documents:
        print(f"  - {doc['source']} ({doc['size_bytes'] // 1024} Ko) -> {doc['path']}")

    print("\n" + "=" * 80)
    print("ÉTAPE 2 — PARSING & PREPROCESSING (extract_text & clean_text)")
    print("=" * 80)
    pages = extract_text(documents)
    print(f"Nombre total de pages contenant du texte extrait : {len(pages)}")
    sample_page = next((p for p in pages if p["source"] == "Wikivoyage_Hammamet.pdf"), pages[0])
    sample_clean = clean_text(sample_page["text"])
    print(f"Extrait nettoyé ({sample_page['source']}, p. {sample_page['page']}) :")
    print("-" * 40)
    print(sample_clean[:500])
    print("-" * 40)

    print("\n" + "=" * 80)
    print(f"ÉTAPE 3 — CHUNKING (split_documents | chunk_size={CHUNK_SIZE}, overlap={CHUNK_OVERLAP})")
    print("=" * 80)
    chunks = split_documents(pages, chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP)
    print(f"Nombre total de chunks générés : {len(chunks)}")
    for i, chunk in enumerate(chunks[:3], start=1):
        print(f"\n[Chunk #{i}] Métadonnées : chunk_id={chunk['chunk_id']}, source={chunk['source']}, page={chunk['page']}")
        print(f"Contenu ({len(chunk['text'])} caractères) :\n{chunk['text'][:350]}...")

    print("\n" + "=" * 80)
    print("ÉTAPE 4 & 5 — EMBEDDINGS & INDEXING (get_embedding_model, embed_chunks, build_index)")
    print("=" * 80)
    model = get_embedding_model()
    _, dim = embed_chunks(chunks[:2], model=model)
    print(f"Vérification sur échantillon — dimension des embeddings : {dim}")
    index_stats = build_index(chunks=chunks, reset=True)
    print(f"Résumé indexation : {index_stats}")

    print("\n" + "=" * 80)
    print(f"ÉTAPE 6 — RETRIEVAL (retrieve | k={DEFAULT_TOP_K})")
    print("=" * 80)
    demo_question = "Quels lieux visiter à Hammamet et comment s'y rendre depuis Tunis ?"
    print(f"Question : {demo_question}\n")
    top_chunks = retrieve(demo_question, k=DEFAULT_TOP_K)
    for rank, item in enumerate(top_chunks, start=1):
        print(
            f"  Top {rank} | score={item['score']:.4f} | "
            f"source={item['source']} (p. {item['page']}) | id={item['chunk_id']}"
        )
        print(f"    Extrait : {item['text'][:180].replace(chr(10), ' ')}...")

    print("\n" + "=" * 80)
    print("ÉTAPE 7 — CONTEXT AUGMENTATION (build_prompt)")
    print("=" * 80)
    prompt = build_prompt(demo_question, top_chunks)
    print(f"Longueur du prompt généré : {len(prompt)} caractères")
    print("Aperçu du prompt (600 premiers caractères) :")
    print("-" * 40)
    print(prompt[:600])
    print("-" * 40)

    print("\n" + "=" * 80)
    print("ÉTAPE 8 — ANSWER GENERATION (generate_answer)")
    print("=" * 80)
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if not api_key or api_key == "votre_cle_api_groq_ici":
        print(
            "GROQ_API_KEY non configurée dans .env : étape d'appel LLM ignorée.\n"
            "Ajoutez votre clé dans .env pour tester la génération complète."
        )
    else:
        res_in = generate_answer(demo_question, chunks=top_chunks, score_threshold=SCORE_THRESHOLD)
        print(f"Question : {demo_question}")
        print(f"Réponse :\n{res_in['answer']}\n")
        print("Sources :", [(s["source"], s["page"]) for s in res_in["sources"]])

        out_question = "Quel est le prix du billet coupe-file pour la tour Eiffel ?"
        print(f"\nTest hors corpus : {out_question}")
        res_out = generate_answer(out_question, k=DEFAULT_TOP_K, score_threshold=SCORE_THRESHOLD)
        print(f"Réponse : {res_out['answer']}")
        print(f"Sources : {res_out['sources']}")


if __name__ == "__main__":
    main()
