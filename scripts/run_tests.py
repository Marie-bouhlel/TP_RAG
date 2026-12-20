"""Script d'évaluation automatisée sur 5 questions de test.

Exécute le pipeline RAG (retrieval + génération Groq) sur les questions configurées
et enregistre fidèlement les réponses générées, les sources et les scores dans
`tests_results.md`, sans aucune modification des sorties.

Usage :
    python scripts/run_tests.py
    python scripts/run_tests.py path/to/questions.txt
"""

import sys
from datetime import datetime
from pathlib import Path
from typing import List

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.config import CHROMA_DIR, DEFAULT_TOP_K, LLM_MODEL_NAME, SCORE_THRESHOLD
from src.generator import generate_answer
from src.indexer import build_index
from src.retriever import retrieve

# 5 questions par défaut (remplaçables par un fichier passé en argument ou directement ici)
DEFAULT_TEST_QUESTIONS: List[str] = [
    "Quelles sont les formalités d'entrée (passeport et visa) pour un séjour touristique en Tunisie ?",
    "Que peut-on visiter à Hammamet ?",
    "Pour quoi la ville de Nabeul est-elle réputée et que peut-on y faire ?",
    "Comment se déplacer entre Tunis, Hammamet et Nabeul (train, bus, louage) ?",
    "Quel est le tarif d'entrée du musée du Louvre à Paris ?",
]

OUTPUT_FILE = ROOT_DIR / "tests_results.md"


def load_questions(cli_args: List[str]) -> List[str]:
    """Charge les questions depuis un fichier texte si fourni, sinon utilise DEFAULT_TEST_QUESTIONS."""
    if len(cli_args) > 1:
        q_path = Path(cli_args[1])
        if not q_path.exists():
            raise FileNotFoundError(f"Fichier de questions introuvable : {q_path}")
        lines = [line.strip() for line in q_path.read_text(encoding="utf-8").splitlines() if line.strip()]
        return lines
    return DEFAULT_TEST_QUESTIONS


def main() -> None:
    if not CHROMA_DIR.exists() or not any(CHROMA_DIR.iterdir()):
        print("Base vectorielle absente : construction de l'index...")
        build_index(reset=True)

    questions = load_questions(sys.argv)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    report_lines = [
        "# Résultats des tests RAG",
        "",
        f"- **Date d'exécution :** {timestamp}",
        f"- **Modèle LLM :** `{LLM_MODEL_NAME}`",
        f"- **Top-k :** `{DEFAULT_TOP_K}`",
        f"- **Seuil de similarité :** `{SCORE_THRESHOLD}`",
        f"- **Nombre de questions :** {len(questions)}",
        "",
        "---",
        "",
    ]

    for idx, question in enumerate(questions, start=1):
        print(f"[{idx}/{len(questions)}] Question : {question}")
        chunks = retrieve(question, k=DEFAULT_TOP_K)
        result = generate_answer(
            question=question,
            chunks=chunks,
            k=DEFAULT_TOP_K,
            score_threshold=SCORE_THRESHOLD,
        )

        report_lines.append(f"## Question {idx} : {question}")
        report_lines.append("")
        report_lines.append("**Réponse générée (brute) :**")
        report_lines.append("")
        report_lines.append(result["answer"])
        report_lines.append("")

        if result["sources"]:
            report_lines.append("**Sources retenues :**")
            for src in result["sources"]:
                report_lines.append(
                    f"- `{src['source']}` — page {src['page']} (score : `{src['score']:.4f}`)"
                )
        else:
            report_lines.append("**Sources retenues :** Aucune (information insuffisante dans le corpus).")

        report_lines.append("")
        report_lines.append("**Chunks Top-k (scores de similarité cosinus) :**")
        for rank, c in enumerate(result["chunks"], start=1):
            report_lines.append(
                f"- Top {rank} : `{c['source']}` (p. {c['page']}) — score = `{c['score']:.4f}` (`{c['chunk_id']}`)"
            )
        report_lines.append("")
        report_lines.append("---")
        report_lines.append("")

    OUTPUT_FILE.write_text("\n".join(report_lines), encoding="utf-8")
    print(f"\nRésultats enregistrés fidèlement dans : {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
