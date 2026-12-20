"""Configuration centralisée du pipeline RAG."""

from pathlib import Path

# Chemins du projet
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
CHROMA_DIR = BASE_DIR / "chroma_db"

# Paramètres de découpage (chunking)
CHUNK_SIZE = 800       # Taille maximale d'un chunk en caractères
CHUNK_OVERLAP = 150    # Chevauchement entre deux chunks consécutifs en caractères

# Paramètres d'embedding et d'indexation ChromaDB
EMBEDDING_MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
COLLECTION_NAME = "tunisie_tourisme"
DISTANCE_METRIC = "cosine"

# Paramètres de récupération (retrieval)
DEFAULT_TOP_K = 8
# Seuil minimal de similarité cosinus (entre 0 et 1) pour considérer un passage pertinent.
# Ajusté après tests réels sur questions dans le corpus vs hors corpus.
SCORE_THRESHOLD = 0.32

# Paramètres du LLM (Groq)
LLM_MODEL_NAME = "openai/gpt-oss-20b"
LLM_TEMPERATURE = 0.1
LLM_MAX_TOKENS = 1024

# Réponse standard lorsque le corpus ne contient pas l'information
INSUFFICIENT_INFO_MSG = "Information insuffisante dans le corpus"
