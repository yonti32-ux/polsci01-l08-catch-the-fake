"""Cosine subset of the L08 classroom judge_tools.py used in all six turns."""
from functools import cache

MODEL_ID = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"


@cache
def _embedding_model():
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(MODEL_ID, local_files_only=True)


def cosine_sim(a: str, b: str) -> float:
    """Return the dot product of the two unit-normalized embeddings."""
    left, right = _embedding_model().encode(
        [a, b], normalize_embeddings=True, show_progress_bar=False
    )
    return float(left @ right)
