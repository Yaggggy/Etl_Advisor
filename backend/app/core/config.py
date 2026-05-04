from pydantic_settings import BaseSettings
from typing import Optional
import os
from pathlib import Path

class Settings(BaseSettings):
    # Application
    app_name: str = "ETL_Advisor"
    app_env: str = "development"
    debug: bool = True
    api_port: int = 8000
    log_level: str = "DEBUG"

    # Database
    database_url: str = "postgresql://etl_user:etl_password@localhost:5432/etl_advisor_db"
    sqlalchemy_echo: bool = False

    # Gemini API
    gemini_api_key: str = ""
    gemini_model: str = "gemini-1.5-pro"
    gemini_embedding_model: str = "gemini-embedding-001"

    # Vector Store
    faiss_index_path: str = "./vector_store/faiss_index"
    faiss_metadata_path: str = "./vector_store/metadata.pkl"

    # Celery
    celery_broker_url: str = "redis://localhost:6379/0"
    celery_result_backend: str = "redis://localhost:6379/0"

    # Crawler
    crawl_timeout: int = 30
    crawl_max_depth: int = 5
    crawl_rate_limit: int = 2
    crawl_user_agent: str = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"

    # Embedding
    chunk_size: int = 512
    chunk_overlap: int = 50
    min_chunk_length: int = 100

    # Trusted Domains
    trusted_domains: str = "airflow.apache.org,aws.amazon.com,talend.com,fivetran.com,matillion.com,informatica.com"
    
    # Tool Sources
    tool_sources: str = "apache_airflow,aws_glue,talend,fivetran,matillion,informatica"

    class Config:
        env_file = str(Path(__file__).parent.parent.parent.parent / ".env")
        case_sensitive = False

    def get_trusted_domains(self) -> list:
        """Return list of trusted domains"""
        return [d.strip() for d in self.trusted_domains.split(",")]

    def get_tool_sources(self) -> list:
        """Return list of tool sources"""
        return [t.strip() for t in self.tool_sources.split(",")]

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"

settings = Settings()
