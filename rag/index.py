"""Build a FAISS vector index over the document chunks.

Embeddings are produced locally with sentence-transformers (no API key). To move
embeddings to Azure OpenAI, swap `_embed` for a call to the Azure embeddings
deployment — the rest of the pipeline is unchanged.
"""
from __future__ import annotations

import numpy as np

from . import config
from .ingest import Chunk, load_chunks


class VectorIndex:
    def __init__(self, chunks: list[Chunk], embeddings: np.ndarray, faiss_index):
        self.chunks = chunks
        self.embeddings = embeddings
        self.index = faiss_index

    def search(self, query_vec: np.ndarray, top_k: int) -> list[tuple[Chunk, float]]:
        scores, idx = self.index.search(query_vec.reshape(1, -1), top_k)
        return [(self.chunks[i], float(scores[0][rank]))
                for rank, i in enumerate(idx[0]) if i != -1]


_model = None


def _get_model():
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer
        _model = SentenceTransformer(config.EMBED_MODEL)
    return _model


def embed(texts: list[str]) -> np.ndarray:
    vecs = _get_model().encode(
        texts, normalize_embeddings=True, convert_to_numpy=True
    )
    return vecs.astype("float32")


def build_index(data_dir: str | None = None) -> VectorIndex:
    import faiss

    chunks = load_chunks(data_dir)
    embeddings = embed([c.text for c in chunks])
    # Inner product on normalized vectors == cosine similarity.
    index = faiss.IndexFlatIP(embeddings.shape[1])
    index.add(embeddings)
    return VectorIndex(chunks, embeddings, index)
