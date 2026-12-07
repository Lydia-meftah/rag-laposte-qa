"""Load the source documents and split them into overlapping chunks."""
from __future__ import annotations

import glob
import os
from dataclasses import dataclass

from . import config


@dataclass
class Chunk:
    text: str
    source: str          # file name, e.g. "01_groupe.md"
    chunk_id: int


def _split(text: str, size: int, overlap: int) -> list[str]:
    """Simple character window splitter that tries to break on paragraph gaps."""
    text = text.strip()
    if len(text) <= size:
        return [text]
    chunks, start = [], 0
    while start < len(text):
        end = min(start + size, len(text))
        # Prefer to cut on a paragraph boundary within the window.
        cut = text.rfind("\n\n", start, end)
        if cut == -1 or cut <= start + size // 2:
            cut = end
        chunks.append(text[start:cut].strip())
        if cut >= len(text):
            break
        start = max(cut - overlap, start + 1)
    return [c for c in chunks if c]


def load_chunks(data_dir: str | None = None) -> list[Chunk]:
    data_dir = data_dir or config.DATA_DIR
    chunks: list[Chunk] = []
    for path in sorted(glob.glob(os.path.join(data_dir, "*.md"))):
        with open(path, encoding="utf-8") as fh:
            raw = fh.read()
        source = os.path.basename(path)
        for i, piece in enumerate(_split(raw, config.CHUNK_SIZE, config.CHUNK_OVERLAP)):
            chunks.append(Chunk(text=piece, source=source, chunk_id=i))
    if not chunks:
        raise RuntimeError(f"No documents found in {data_dir!r}")
    return chunks
