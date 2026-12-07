"""Tests for the ingestion / chunking logic (no network required)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from rag import config
from rag.ingest import _split, load_chunks


def test_load_chunks_covers_every_document():
    chunks = load_chunks("data")
    sources = {c.source for c in chunks}
    assert len(sources) == 5
    assert len(chunks) >= len(sources)


def test_chunks_are_non_empty_and_bounded():
    for c in load_chunks("data"):
        assert c.text == c.text.strip()
        assert c.text
        # Allow a small slack over CHUNK_SIZE for a single long sentence.
        assert len(c.text) <= config.CHUNK_SIZE + 200


def test_no_chunk_starts_mid_word():
    # A clean chunk starts with a capital letter, a digit, or a markdown marker,
    # never with a lowercase letter (which would signal a word cut in two).
    for c in load_chunks("data"):
        first = c.text.lstrip("#* ").strip()[:1]
        assert not first.islower(), f"chunk starts mid-word: {c.text[:40]!r}"


def test_split_keeps_short_text_whole():
    assert _split("Une phrase courte.", size=900) == ["Une phrase courte."]
