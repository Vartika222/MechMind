from functools import lru_cache

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

MIN_SIGNING_KEY_LENGTH = 32


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=None, extra="ignore", hide_input_in_errors=True)

    database_url: str = "postgresql://mechmind:mechmind_dev@localhost:5432/mechmind"

    # Login stays off (503) until both of these are set.
    firebase_project_id: str = ""
    jwt_signing_key: SecretStr = SecretStr("")

    access_token_ttl_seconds: int = Field(default=1800, ge=60, le=86400)
    # Pilot is India only. Should match the SMS region policy in the Firebase console.
    auth_allowed_phone_prefix: str = "+91"

    # Proxies in front of the API that append to X-Forwarded-For. 0 means the header is
    # ignored, because any client can forge it.
    trusted_proxy_hops: int = Field(default=0, ge=0)

    # Per-IP is loose because Indian mobile carriers put many phones behind one IPv4 address.
    login_limit_per_ip: int = Field(default=30, ge=1)
    login_limit_per_ip_window_seconds: int = Field(default=600, ge=1)
    login_limit_per_phone: int = Field(default=20, ge=1)
    login_limit_per_phone_window_seconds: int = Field(default=3600, ge=1)
    api_limit_per_user: int = Field(default=120, ge=1)
    api_limit_per_user_window_seconds: int = Field(default=60, ge=1)

    max_body_bytes: int = Field(default=1_000_000, ge=1)

    @field_validator("jwt_signing_key")
    @classmethod
    def _strong_signing_key(cls, value: SecretStr) -> SecretStr:
        key = value.get_secret_value()
        if key and len(key) < MIN_SIGNING_KEY_LENGTH:
            raise ValueError(
                f"JWT_SIGNING_KEY needs at least {MIN_SIGNING_KEY_LENGTH} characters. "
                "Generate one with: openssl rand -hex 32"
            )
        return value

    @property
    def login_enabled(self) -> bool:
        return bool(self.firebase_project_id and self.jwt_signing_key.get_secret_value())

    @property
    def sqlalchemy_url(self) -> str:
        """DATABASE_URL in .env uses the plain postgresql:// scheme; SQLAlchemy needs the driver."""
        url = self.database_url
        for prefix in ("postgresql://", "postgres://"):
            if url.startswith(prefix):
                return "postgresql+psycopg://" + url[len(prefix) :]
        return url


@lru_cache
def get_settings() -> Settings:
    return Settings()
