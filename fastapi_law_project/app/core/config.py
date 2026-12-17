from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Legal HR Agent API"
    database_url: str = "sqlite+aiosqlite:///./chat.db"
    llm_api_key: str = ""
    llm_base_url: str = "https://api.groq.com/openai/v1"
    llm_model: str = ""
    embedding_model: str = "AITeamVN/Vietnamese_Embedding"
    index_path: str = "data/index/chroma"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
