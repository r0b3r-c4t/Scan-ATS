from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    # Application
    app_name: str
    app_description: str
    app_version: str

    host: str
    port: int

    # CORS
    cors_origins: str

    # MongoDB
    mongodb_uri: str
    mongodb_database: str

    # Ollama
    ollama_host: str
    ollama_model: str

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    @property
    def cors_origins_list(self) -> list[str]:
        return [
            origin.strip()
            for origin in self.cors_origins.split(",")
            if origin.strip()
        ]


settings = Settings()