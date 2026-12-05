import os
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Settings:
    openai_api_key: str | None
    openai_chat_model: str
    openai_embedding_model: str

    @classmethod
    def from_environment(cls) -> "Settings":
        return cls(
            openai_api_key=os.getenv("OPENAI_API_KEY") or None,
            openai_chat_model=os.getenv("OPENAI_CHAT_MODEL") or "gpt-4.1-mini",
            openai_embedding_model=os.getenv("OPENAI_EMBEDDING_MODEL")
            or "text-embedding-3-small",
        )
