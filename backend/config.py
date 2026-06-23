from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Groq (prioridade 1)
    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"

    # OpenRouter (prioridade 2)
    openrouter_api_key: str = ""
    openrouter_model: str = "google/gemini-2.5-flash:free"

    # OpenAI (prioridade 3)
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"

    # Ollama local (prioridade 4)
    ollama_base_url: str = "http://localhost:11434/v1"
    ollama_model: str = "llama3.2"

    database_path: str = "data/detetive.db"

    class Config:
        env_file = ".env"
        extra = "ignore"

    @property
    def provider(self) -> str:
        if self.groq_api_key.strip():
            return "groq"
        if self.openrouter_api_key.strip():
            return "openrouter"
        if self.openai_api_key.strip():
            return "openai"
        return "ollama"

    @property
    def model(self) -> str:
        mapping = {
            "groq": self.groq_model,
            "openrouter": self.openrouter_model,
            "openai": self.openai_model,
            "ollama": self.ollama_model,
        }
        return mapping[self.provider]

    @property
    def api_key(self) -> str:
        mapping = {
            "groq": self.groq_api_key,
            "openrouter": self.openrouter_api_key,
            "openai": self.openai_api_key,
            "ollama": "ollama",
        }
        return mapping[self.provider]

    @property
    def base_url(self) -> str | None:
        urls = {
            "groq": "https://api.groq.com/openai/v1",
            "openrouter": "https://openrouter.ai/api/v1",
            "openai": None,
            "ollama": self.ollama_base_url,
        }
        return urls[self.provider]

    @property
    def supports_json_mode(self) -> bool:
        return self.provider in ("groq", "openai")


settings = Settings()
