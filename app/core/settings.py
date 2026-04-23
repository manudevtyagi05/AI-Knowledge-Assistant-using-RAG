from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")

    APP_NAME: str = "RAG Assistant"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    ENVIRONMENT: str = "development"
    DATABASE_URL: str = "sqlite:///./data/rag.db"

    HUGGINGFACEHUB_ACCESS_TOKEN: str
    HUGGINGFACE_EMBEDDING_MODEL: str
    HUGGINGFACE_CHAT_MODEL: str


settings = Settings()
