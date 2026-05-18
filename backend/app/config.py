from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    llm_provider: str = "mock"
    anthropic_api_key: str = ""
    openai_api_key: str = ""
    ollama_base_url: str = "http://localhost:11434"
    llm_base_url: str = ""
    llm_model: str = ""
    session_ttl_seconds: int = 3600
    tmp_dir: str = "/tmp/threatmodel"

    model_config = {"env_file": "../.env", "extra": "ignore"}


settings = Settings()
