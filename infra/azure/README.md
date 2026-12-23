# Déploiement Azure

Ce dossier décrit l'architecture Azure visée pour ce projet. Pour l'instant,
seule la génération avec Azure OpenAI est branchée dans le code.

## Architecture cible

```
Utilisateur → Azure Container Apps (app Gradio)
                     │
                     ├── Azure OpenAI  → déploiement chat (gpt-4o-mini)
                     │                 → déploiement embeddings (text-embedding-3-small)
                     └── Azure AI Search → index vectoriel (remplace FAISS)
```

- **Azure OpenAI** fournit la génération et les embeddings (clés + endpoint).
- **Azure AI Search** héberge l'index vectoriel et la recherche hybride
  (mots-clés + vecteurs), à la place de l'index FAISS en mémoire.
- **Azure Container Apps** héberge l'application conteneurisée, avec mise à
  l'échelle automatique (scale-to-zero possible).

## 1. Provisionner les ressources IA

```bash
az group create -n rg-rag-laposte -l francecentral
az deployment group create -g rg-rag-laposte -f infra/azure/main.bicep
```

Le `main.bicep` crée le compte Azure OpenAI (déploiements chat + embeddings) et
le service Azure AI Search, et renvoie leurs endpoints.

## 2. Configurer l'application

```bash
export LLM_PROVIDER=azure
export AZURE_OPENAI_ENDPOINT="https://<resource>.openai.azure.com/"
export AZURE_OPENAI_API_KEY="<clé>"
export LLM_MODEL="gpt-4o-mini"          # nom du déploiement chat
```

Les secrets se stockent dans **Azure Key Vault** et s'injectent dans Container
Apps comme variables d'environnement (ne jamais committer de clé).

## 3. Déployer l'application

```bash
az containerapp up \
  --name ca-rag-laposte \
  --resource-group rg-rag-laposte \
  --source . \
  --ingress external --target-port 7860 \
  --env-vars LLM_PROVIDER=azure LLM_MODEL=gpt-4o-mini
```

## Ce qui reste à faire

Aujourd'hui, `LLM_PROVIDER=azure` ne change que la génération. Pour arriver à
l'architecture ci-dessus, il faut encore brancher les embeddings Azure et
remplacer FAISS par Azure AI Search dans `rag/index.py`.
