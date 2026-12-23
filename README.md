# RAG sur les documents publics de La Poste

On pose une question sur le groupe La Poste, l'application cherche les passages utiles dans un petit corpus de documents publics et répond en citant ses sources.

Démo : https://huggingface.co/spaces/lylyze/rag-laposte-qa

![Capture de la démo](docs/demo.jpg)

## Fonctionnement

1. `rag/ingest.py` découpe les documents par paragraphe (ou par phrase si le paragraphe est trop long), sans couper les mots.
2. `rag/index.py` calcule les embeddings avec sentence-transformers et les range dans un index FAISS.
3. `rag/pipeline.py` récupère les 4 passages les plus proches et les donne au modèle, qui doit répondre uniquement à partir de ces extraits.

Si le modèle ne répond pas, l'application renvoie directement les passages trouvés.

## Lancer en local

```bash
pip install -r requirements.txt
python app.py        # http://localhost:7860
```

Les embeddings tournent en local. La génération passe par l'API Hugging Face.

## Changer de modèle

Le fournisseur se choisit avec `LLM_PROVIDER` : `hf` (par défaut), `openai` ou `azure`. Pour Azure OpenAI :

```bash
export LLM_PROVIDER=azure
export AZURE_OPENAI_ENDPOINT="https://<resource>.openai.azure.com/"
export AZURE_OPENAI_API_KEY="<clé>"
export LLM_MODEL="gpt-4o-mini"   # nom du déploiement
```

## Limites

- Seule la génération bascule sur Azure. Les embeddings et la recherche restent en local avec FAISS.
- `infra/azure/` contient un fichier Bicep qui prévoit aussi Azure AI Search, mais le code Python ne l'utilise pas encore.
- Le corpus est petit : 5 fiches de synthèse écrites à partir de documents publics (Rapport intégré 2024, Essentiel 2025, politique climat, communiqués). La source est indiquée dans chaque fiche.
- Les tests couvrent le découpage, pas la qualité des réponses.
