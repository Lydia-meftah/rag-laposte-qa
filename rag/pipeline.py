"""Retrieve relevant chunks and generate a grounded answer.

Generation is provider-swappable (see rag/config.py):
  - hf     : Hugging Face Inference API (default, free, used on the public demo)
  - openai : OpenAI chat completions
  - azure  : Azure OpenAI chat completions
If generation is unavailable, the pipeline degrades gracefully to an extractive
answer built from the retrieved passages, so the demo never hard-fails.
"""
from __future__ import annotations

from dataclasses import dataclass

from . import config
from .index import VectorIndex, build_index, embed


@dataclass
class Answer:
    text: str
    sources: list[str]
    passages: list[str]


_index: VectorIndex | None = None


def get_index() -> VectorIndex:
    global _index
    if _index is None:
        _index = build_index()
    return _index


def _format_context(hits) -> tuple[str, list[str]]:
    blocks, sources = [], []
    for chunk, _score in hits:
        tag = chunk.source
        blocks.append(f"[{tag}]\n{chunk.text}")
        if tag not in sources:
            sources.append(tag)
    return "\n\n".join(blocks), sources


def _generate(question: str, context: str) -> str | None:
    messages = [
        {"role": "system", "content": config.SYSTEM_PROMPT},
        {"role": "user",
         "content": f"Extraits:\n\n{context}\n\nQuestion: {question}"},
    ]
    provider = config.LLM_PROVIDER
    try:
        if provider == "hf":
            from huggingface_hub import InferenceClient
            client = InferenceClient(model=config.LLM_MODEL)
            out = client.chat_completion(messages=messages, max_tokens=512, temperature=0.2)
            return out.choices[0].message.content.strip()

        if provider == "openai":
            from openai import OpenAI
            client = OpenAI()
            out = client.chat.completions.create(
                model=config.LLM_MODEL, messages=messages, temperature=0.2)
            return out.choices[0].message.content.strip()

        if provider == "azure":
            from openai import AzureOpenAI
            client = AzureOpenAI(
                azure_endpoint=config.AZURE_OPENAI_ENDPOINT,
                api_key=config.AZURE_OPENAI_API_KEY,
                api_version=config.AZURE_OPENAI_API_VERSION,
            )
            out = client.chat.completions.create(
                model=config.LLM_MODEL, messages=messages, temperature=0.2)
            return out.choices[0].message.content.strip()
    except Exception as exc:  # noqa: BLE001 - demo should not crash
        print(f"[generation disabled: {exc}]")
        return None
    return None


def answer(question: str, top_k: int | None = None) -> Answer:
    top_k = top_k or config.TOP_K
    index = get_index()
    hits = index.search(embed([question])[0], top_k)
    context, sources = _format_context(hits)

    text = _generate(question, context)
    if not text:
        # Extractive fallback: return the most relevant passage.
        best = hits[0][0].text if hits else "Aucun passage pertinent trouvé."
        text = ("Génération indisponible — extrait le plus pertinent :\n\n"
                + best)
    return Answer(text=text, sources=sources, passages=[c.text for c, _ in hits])
