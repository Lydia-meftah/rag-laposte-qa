"""Load the source documents and split them into clean, self-contained chunks.

Chunks never break inside a word: documents are split on paragraph boundaries and
greedily packed up to CHUNK_SIZE. A paragraph longer than CHUNK_SIZE is split on
sentence boundaries instead.
"""
from __future__ import annotations

import glob
import os
import re
from dataclasses import dataclass

from . import config


@dataclass
class Chunk:
    text: str
    source: str          # file name, e.g. "01_groupe.md"
    chunk_id: int


def _paragraphs(text: str) -> list[str]:
    return [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]


def _sentences(paragraph: str) -> list[str]:
    parts = re.split(r"(?<=[.!?»])\s+", paragraph)
    return [s.strip() for s in parts if s.strip()]


def _pack(units: list[str], size: int, joiner: str) -> list[str]:
    """Greedily pack units into pieces no longer than `size` (never splitting a unit)."""
    pieces, buf = [], ""
    for u in units:
        if not buf:
            buf = u
        elif len(buf) + len(joiner) + len(u) <= size:
            buf = buf + joiner + u
        else:
            pieces.append(buf)
            buf = u
    if buf:
        pieces.append(buf)
    return pieces


def _split(text: str, size: int) -> list[str]:
    chunks: list[str] = []
    buf = ""
    for para in _paragraphs(text):
        if len(para) > size:
            # Flush what we have, then split the long paragraph by sentences.
            if buf:
                chunks.append(buf)
                buf = ""
            chunks.extend(_pack(_sentences(para), size, " "))
        elif not buf:
            buf = para
        elif len(buf) + 2 + len(para) <= size:
            buf = buf + "\n\n" + para
        else:
            chunks.append(buf)
            buf = para
    if buf:
        chunks.append(buf)
    return [c.strip() for c in chunks if c.strip()]


def load_chunks(data_dir: str | None = None) -> list[Chunk]:
    data_dir = data_dir or config.DATA_DIR
    chunks: list[Chunk] = []
    for path in sorted(glob.glob(os.path.join(data_dir, "*.md"))):
        with open(path, encoding="utf-8") as fh:
            raw = fh.read()
        source = os.path.basename(path)
        for i, piece in enumerate(_split(raw, config.CHUNK_SIZE)):
            chunks.append(Chunk(text=piece, source=source, chunk_id=i))
    if not chunks:
        raise RuntimeError(f"No documents found in {data_dir!r}")
    return chunks
