# RAG — Assistant documentaire La Poste (Azure-ready)

Pipeline **RAG** (Retrieval-Augmented Generation) de questions-réponses sur un
corpus de documents **publics** du groupe La Poste. Le code est pensé pour le
cloud : il tourne en local / sur Hugging Face avec des modèles open-source, et
bascule sur **Azure OpenAI + Azure AI Search** par simple configuration.

**Démo en ligne :** https://huggingface.co/spaces/lylyze/rag-laposte-qa
(app directe, plein écran : https://lylyze-rag-laposte-qa.static.hf.space)

![Démo — recherche sémantique sur des documents publics du groupe La Poste](docs/demo.jpg)

## Ce que ça montre

- Chaîne RAG complète : ingestion → *chunking* → embeddings → index vectoriel
  → recherche sémantique → génération ancrée dans les sources.
- **Réponses citées** : chaque réponse renvoie les documents sources utilisés.
- **Architecture *provider-swappable*** : le même code fonctionne avec un modèle
  local (Hugging Face) ou avec Azure OpenAI, choisi par variable d'environnement.
- **Infrastructure as Code** : déploiement Azure décrit en Bicep
  (`infra/azure/`).

## Architecture

```
            ingestion            embeddings           génération
 data/*.md ──────────▶ chunks ──────────▶ index ──────────▶ réponse citée
                                  (FAISS en local /         (HF en local /
                                   Azure AI Search)          Azure OpenAI)
```

## Lancer en local

```bash
pip install -r requirements.txt
python app.py        # http://localhost:7860
```

Par défaut, la génération utilise l'API d'inférence Hugging Face
(`LLM_PROVIDER=hf`). Les embeddings sont calculés localement avec
`sentence-transformers` — aucune clé payante n'est nécessaire.

## Basculer sur Azure

```bash
export LLM_PROVIDER=azure
export AZURE_OPENAI_ENDPOINT="https://<resource>.openai.azure.com/"
export AZURE_OPENAI_API_KEY="<clé>"
export LLM_MODEL="gpt-4o-mini"   # nom du déploiement chat Azure OpenAI
```

Provisionnement et déploiement complets : **[`infra/azure/`](infra/azure/)**
(Bicep + Azure Container Apps).

## Structure

```
app.py              # démo Gradio (point d'entrée du Space)
rag/
  config.py         # configuration (provider, chunking, retrieval)
  ingest.py         # chargement + découpage des documents
  index.py          # embeddings + index vectoriel FAISS
  pipeline.py       # recherche + génération (hf / openai / azure)
data/               # corpus public La Poste (synthèses + sources)
infra/azure/        # déploiement Azure (Bicep, guide)
```

## Corpus et sources

Le corpus (`data/`) est constitué de synthèses factuelles rédigées à partir de
documents publics du groupe La Poste (Rapport intégré 2024, Essentiel 2025,
politique climat, communiqués), avec la source indiquée dans chaque fichier.
Il sert de base de connaissances à la démonstration.

## Stack

`Python` · `sentence-transformers` · `FAISS` · `Hugging Face` · `Gradio` ·
`Azure OpenAI` · `Azure AI Search` · `Bicep`
