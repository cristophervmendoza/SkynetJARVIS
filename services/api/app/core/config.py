from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "Nexa AI Workspace API"
    app_version: str = "0.1.0"
    debug: bool = True

    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/nexa"
    redis_url: str = "redis://localhost:6379/0"

    secret_key: str = "change-this-in-production"
    access_token_expire_minutes: int = 60 * 24
    algorithm: str = "HS256"

    openai_api_key: str = ""
    anthropic_api_key: str = ""
    google_api_key: str = ""
    grok_api_key: str = ""

    stripe_secret_key: str = ""
    stripe_webhook_secret: str = ""

    sentry_dsn: str = ""

    cors_origins: list[str] = ["http://localhost:3000"]

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()

# Static catalogs consumed by routes/settings.py. Moved here as-is from the
# route file - purely relocated static data, not derived from real provider
# availability (most of these providers have no client implementation yet).
DEFAULT_MODEL_CONFIG = {
    "cheap": "gpt-4o-mini",
    "powerful": "claude-sonnet-4-20250514",
    "code": "claude-sonnet-4-20250514",
    "vision": "gpt-4o",
    "image": "dall-e-3",
    "video": "runway-gen3",
    "audio": "elevenlabs-multilingual-v2",
    "embedding": "text-embedding-3-small",
}

PROVIDER_CATALOG = {
    "cloud": [
        {"id": "openai", "name": "OpenAI", "models": ["gpt-4o", "gpt-4o-mini", "gpt-4-turbo", "o3-mini"]},
        {"id": "anthropic", "name": "Anthropic", "models": ["claude-sonnet-4-20250514", "claude-3-haiku", "claude-3-opus"]},
        {"id": "google", "name": "Google Gemini", "models": ["gemini-2.0-flash", "gemini-2.0-pro"]},
        {"id": "grok", "name": "xAI Grok", "models": ["grok-2", "grok-2-mini"]},
        {"id": "mistral", "name": "Mistral", "models": ["mistral-large", "mistral-small"]},
        {"id": "deepseek", "name": "DeepSeek", "models": ["deepseek-chat", "deepseek-coder"]},
    ],
    "local": [
        {"id": "ollama", "name": "Ollama", "models": ["llama3", "mistral", "codellama"]},
        {"id": "lmstudio", "name": "LM Studio", "models": ["local-model"]},
        {"id": "vllm", "name": "vLLM", "models": ["custom"]},
    ],
    "image": [
        {"id": "stability", "name": "Stability AI", "models": ["stable-diffusion-3"]},
        {"id": "replicate", "name": "Replicate", "models": ["flux"]},
    ],
    "video": [
        {"id": "runway", "name": "Runway", "models": ["gen-3"]},
        {"id": "luma", "name": "Luma", "models": ["ray"]},
    ],
}
