from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Example: postgresql+psycopg2://user:pass@host:5432/dbname
    database_url: str = "postgresql+psycopg2://sc_user:sc_pass@localhost:5432/sc_db"
    warranty_api_base_url: str = "http://localhost:8001"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
