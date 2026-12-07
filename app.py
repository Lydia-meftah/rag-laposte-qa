"""Gradio demo — Q&A over public La Poste documents (RAG).

Entry point for the Hugging Face Space. Builds the vector index once at startup,
then answers questions with retrieved, cited context.
"""
import gradio as gr

from rag.pipeline import answer, get_index

# Warm up the index at startup so the first question is fast.
get_index()

EXAMPLES = [
    "Qui sont les actionnaires du groupe La Poste ?",
    "Quel est le chiffre d'affaires du groupe et sa répartition par métier ?",
    "Quelle est la trajectoire climat de La Poste ?",
    "Quel est le lien entre La Banque Postale et CNP Assurances ?",
    "Pourquoi La Poste est-elle une entreprise à mission ?",
]


def respond(question, history):
    result = answer(question)
    srcs = ", ".join(result.sources)
    return f"{result.text}\n\n---\n*Sources : {srcs}*"


demo = gr.ChatInterface(
    fn=respond,
    title="La Poste — Assistant documentaire (RAG)",
    description=(
        "Pose une question sur le groupe La Poste. Les réponses sont générées "
        "à partir d'un corpus de documents publics, avec citation des sources. "
        "Pipeline RAG *Azure-ready* (voir le dépôt GitHub)."
    ),
    examples=EXAMPLES,
    theme="soft",
)

if __name__ == "__main__":
    demo.launch()
