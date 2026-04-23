from functools import lru_cache

from langchain_huggingface.embeddings import HuggingFaceEndpointEmbeddings

from app.core.settings import settings


@lru_cache(maxsize=1)
def get_embedding_model() -> HuggingFaceEndpointEmbeddings:
    """
    Remote embeddings through Hugging Face API / endpoint.
    Uses HUGGINGFACEHUB_API_TOKEN from environment.
    """
    return HuggingFaceEndpointEmbeddings(
        model=settings.HUGGINGFACE_EMBEDDING_MODEL,
        huggingfacehub_api_token=settings.HUGGINGFACEHUB_ACCESS_TOKEN,
    )
