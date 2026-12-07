"""Central configuration — provider-swappable.

The pipeline runs identically whether embeddings and generation are served by a
local open-source model (default, free, used on the public demo) or by a managed
cloud provider such as Azure OpenAI. Switch with the LLM_PROVIDER environment
variable; see infra/azure/ for the Azure deployment.
"""
import os

# Where the source documents live.
DATA_DIR = os.getenv("DATA_DIR", "data")

# Chunking.
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "900"))        # characters
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "150"))

# Retrieval.
TOP_K = int(os.getenv("TOP_K", "4"))

# Embeddings — a local multilingual model by default (no API key required).
EMBED_MODEL = os.getenv(
    "EMBED_MODEL", "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
)

# Generation provider: "hf" (default), "openai" or "azure".
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "hf").lower()

# Model id used for generation. Meaning depends on the provider:
#   hf     -> a model served by the Hugging Face Inference API
#   openai -> an OpenAI chat model
#   azure  -> the *deployment name* of your Azure OpenAI chat model
LLM_MODEL = os.getenv("LLM_MODEL", "meta-llama/Llama-3.2-3B-Instruct")

# Azure OpenAI settings (only used when LLM_PROVIDER == "azure").
AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT", "")
AZURE_OPENAI_API_KEY = os.getenv("AZURE_OPENAI_API_KEY", "")
AZURE_OPENAI_API_VERSION = os.getenv("AZURE_OPENAI_API_VERSION", "2024-06-01")

SYSTEM_PROMPT = (
    "Tu es un assistant qui répond à des questions sur le groupe La Poste "
    "en t'appuyant UNIQUEMENT sur les extraits de documents fournis. "
    "Si l'information ne figure pas dans les extraits, dis-le clairement. "
    "Réponds en français, de façon concise, et cite les sources entre crochets."
)
