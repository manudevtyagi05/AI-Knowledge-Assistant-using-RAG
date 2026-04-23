from functools import lru_cache

from langchain_huggingface import ChatHuggingFace, HuggingFaceEndpoint

from app.core.settings import settings


@lru_cache(maxsize=1)
def get_chat_model() -> ChatHuggingFace:
    """
    Remote chat model through Hugging Face.
    HuggingFaceEndpoint can use serverless Inference Providers or dedicated Endpoints.
    """
    llm = HuggingFaceEndpoint(
        repo_id=settings.HUGGINGFACE_CHAT_MODEL,
        task="text-generation",
        huggingfacehub_api_token=settings.HUGGINGFACEHUB_ACCESS_TOKEN,
        temperature=0.1,
        max_new_tokens=512,
    )
    return ChatHuggingFace(llm=llm)
