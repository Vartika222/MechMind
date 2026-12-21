from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=None, extra="ignore")

    database_url: str = "postgresql://mechmind:mechmind_dev@localhost:5432/mechmind"

    @property
    def sqlalchemy_url(self) -> str:
        """DATABASE_URL in .env uses the plain postgresql:// scheme; SQLAlchemy needs the driver."""
        url = self.database_url
        for prefix in ("postgresql://", "postgres://"):
            if url.startswith(prefix):
                return "postgresql+psycopg://" + url[len(prefix) :]
        return url

    @property
    def psycopg_url(self) -> str:
        """Plain libpq URL for psycopg (drops a SQLAlchemy driver suffix if present)."""
        return self.database_url.replace("postgresql+psycopg://", "postgresql://", 1)


@lru_cache
def get_settings() -> Settings:
    return Settings()
