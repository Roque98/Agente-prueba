import os
import logging
from pydantic import validator
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    openai_api_key: str
    openai_model: str = "gpt-5-turbo"
    openai_temperature: float = 0.7
    sql_server_host: str = "localhost"
    sql_server_port: int = 1433
    sql_server_database: str
    sql_server_username: str
    sql_server_password: str
    sql_server_driver: str = "ODBC Driver 17 for SQL Server"
    # Redis configuration (kept for reference, not used)
    # redis_host: str = "localhost"
    # redis_port: int = 6379
    # redis_db: int = 0
    log_level: str = "INFO"
    max_context_messages: int = 10

    @validator('openai_api_key')
    def validate_openai_key(cls, v):
        if not v or not v.startswith('sk-'):
            raise ValueError('Valid OpenAI API key is required')
        return v

    @property
    def sql_connection_string(self) -> str:
        # Use working connection string format with URL encoding
        from urllib.parse import quote_plus
        password_encoded = quote_plus(self.sql_server_password)
        driver_encoded = self.sql_server_driver.replace(' ', '+')
        return (
            f"mssql+pyodbc://{self.sql_server_username}:{password_encoded}@"
            f"{self.sql_server_host}/"
            f"{self.sql_server_database}?driver={driver_encoded}&Encrypt=no&TrustServerCertificate=yes"
        )

    model_config = {
        "env_file": ".env",
        "case_sensitive": False,
        "extra": "ignore"  # Ignore extra environment variables
    }

settings = Settings()

logging.basicConfig(
    level=getattr(logging, settings.log_level.upper()),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)