from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    app_name: str = Field(default="x-finance-agent", alias="APP_NAME")
    app_env: str = Field(default="dev", alias="APP_ENV")
    database_url: str = Field(
        default="sqlite+aiosqlite:///./x_finance_agent.sqlite3",
        alias="DATABASE_URL",
    )
    openai_api_key: str = Field(default="replace-me", alias="OPENAI_API_KEY")
    openai_model: str = Field(default="gpt-4.1-mini", alias="OPENAI_MODEL")
    x_cdp_endpoint: str = Field(default="http://127.0.0.1:9222", alias="X_CDP_ENDPOINT")
    x_comments_limit: int = Field(default=20, alias="X_COMMENTS_LIMIT")
    x_collector_retries: int = Field(default=2, alias="X_COLLECTOR_RETRIES")
    x_diagnostics_dir: Path = Field(default=Path("./reports/diagnostics"), alias="X_DIAGNOSTICS_DIR")
    x_user_data_dir: Path = Field(default=Path("./data/x-profile"), alias="X_USER_DATA_DIR")
    reports_dir: Path = Field(default=Path("./reports"), alias="REPORTS_DIR")
    telegram_bot_token: str | None = Field(default=None, alias="TELEGRAM_BOT_TOKEN")
    telegram_chat_id: str | None = Field(default=None, alias="TELEGRAM_CHAT_ID")


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]
