from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = (
        "postgresql+psycopg://stock_user:stock_password"
        "@localhost:5432/stock_db"
    )

    finnhub_api_key: str | None = None
    kafka_bootstrap_servers: str = "kafka:9092"
    redis_url: str = "redis://redis:6379/0"


    model_config = SettingsConfigDict(extra="ignore")


settings = Settings()