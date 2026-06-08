from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "Self-Hosted Control App"
    secret_key: str = "replace-this-with-a-long-random-secret"
    access_token_expire_minutes: int = 1440
    database_url: str = "sqlite:///./data/app.db"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    class Config:
        env_file = ".env"

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


settings = Settings()
