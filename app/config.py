import os
from typing import Optional
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    google_api_key: str = Field(default="", validation_alias="GOOGLE_API_KEY")
    gemini_model: str = Field(default="gemini-2.5-flash", validation_alias="GEMINI_MODEL")
    embedding_model: str = Field(default="all-MiniLM-L6-v2", validation_alias="EMBEDDING_MODEL")
    chroma_persist_dir: str = Field(default="./data/chroma", validation_alias="CHROMA_PERSIST_DIR")
    top_k: int = Field(default=5, validation_alias="TOP_K")
    chunk_size: int = Field(default=800, validation_alias="CHUNK_SIZE")
    chunk_overlap: int = Field(default=120, validation_alias="CHUNK_OVERLAP")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    def get_effective_api_key(self) -> str:
        """Returns valid API key from GOOGLE_API_KEY or GEMINI_API_KEY env var."""
        if self.google_api_key and self.google_api_key != "your_gemini_api_key_here":
            return self.google_api_key
        return os.getenv("GEMINI_API_KEY", "")

    def is_api_key_valid(self) -> bool:
        """Returns True if a non-placeholder API key is configured."""
        key = self.get_effective_api_key()
        return bool(key and key != "your_gemini_api_key_here")


settings = Settings()
