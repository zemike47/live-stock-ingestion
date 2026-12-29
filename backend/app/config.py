from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = (
        "postgresql+psycopg://stock_user:stock_password"
        "@localhost:5432/stock_db"
    )

    model_config = SettingsConfigDict(extra="ignore")


settings = Settings()

