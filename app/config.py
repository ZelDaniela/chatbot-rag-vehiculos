import os
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    embedding_model: str = "text-embedding-3-small"
    vector_store_path: str = os.path.join(os.path.dirname(__file__), "..", "data", "vector_db")
    chunk_size: int = 1000
    chunk_overlap: int = 200
    k_retrieval: int = 4
    temperature: float = 0.0
    max_tokens: int = 1024
    app_title: str = "Chatbot RAG - Documentación Técnica / Catálogo Vehículos"
    app_version: str = "1.0.0"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
