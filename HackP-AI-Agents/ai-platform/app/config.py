"""
Application Configuration — Environment variables and settings
Loads from .env file if present
"""

import os
import logging
from dataclasses import dataclass, field
from typing import List, Optional
from pathlib import Path

logger = logging.getLogger(__name__)

# Load .env file if it exists
try:
    from dotenv import load_dotenv
    env_path = Path(__file__).parent.parent / ".env"
    if env_path.exists():
        load_dotenv(env_path)
        logger.info("Loaded .env from %s", env_path)
except ImportError:
    pass


@dataclass
class Settings:
    # ── Application ──
    APP_NAME: str = "ACPIA — AI Platform"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # ── PostgreSQL ──
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str = "acpia"
    POSTGRES_USER: str = "acpia"
    POSTGRES_PASSWORD: str = ""

    # ── MongoDB ──
    MONGO_URI: str = ""
    MONGO_DB: str = "acpia"

    # ── Neo4j ──
    NEO4J_URI: str = "bolt://localhost:7687"
    NEO4J_USER: str = "neo4j"
    NEO4J_PASSWORD: str = ""

    # ── Vector Database (Upstash) ──
    VECTOR_URL: str = ""
    VECTOR_TOKEN: str = ""

    # ── Redis (Upstash) ──
    REDIS_URL: str = ""
    REDIS_TOKEN: str = ""

    # ── MinIO ──
    MINIO_ENDPOINT: str = "localhost:9000"
    MINIO_ACCESS_KEY: str = ""
    MINIO_SECRET_KEY: str = ""
    MINIO_BUCKET: str = "acpia-evidence"

    # ── NVIDIA NIM ──
    NIM_BASE_URL: str = "https://integrate.api.nvidia.com/v1"
    NIM_API_KEY: str = ""

    # ── CORS ──
    CORS_ORIGINS: str = "http://localhost:8000"

    # ── Pipeline ──
    MAX_CONCURRENT_AGENTS: int = 8
    AGENT_TIMEOUT_SECONDS: int = 300
    MAX_RETRY_ATTEMPTS: int = 3

    # ── Upload Limits ──
    MAX_UPLOAD_SIZE_MB: int = 100

    # ── API Auth ──
    API_KEY: str = ""

    @property
    def postgres_url(self) -> str:
        return (
            f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    @property
    def cors_origins_list(self) -> List[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]

    @property
    def max_upload_size_bytes(self) -> int:
        return self.MAX_UPLOAD_SIZE_MB * 1024 * 1024


def get_settings() -> Settings:
    """Load settings from environment variables with defaults."""
    settings = Settings(
        DEBUG=os.getenv("DEBUG", "true").lower() == "true",
        POSTGRES_HOST=os.getenv("POSTGRES_HOST", "localhost"),
        POSTGRES_PORT=int(os.getenv("POSTGRES_PORT", "5432")),
        POSTGRES_DB=os.getenv("POSTGRES_DB", "acpia"),
        POSTGRES_USER=os.getenv("POSTGRES_USER", "acpia"),
        POSTGRES_PASSWORD=os.getenv("POSTGRES_PASSWORD", ""),
        MONGO_URI=os.getenv("MONGO_URI", ""),
        MONGO_DB=os.getenv("MONGO_DB", "acpia"),
        NEO4J_URI=os.getenv("NEO4J_URI", "bolt://localhost:7687"),
        NEO4J_USER=os.getenv("NEO4J_USER", "neo4j"),
        NEO4J_PASSWORD=os.getenv("NEO4J_PASSWORD", ""),
        VECTOR_URL=os.getenv("VECTOR_URL", ""),
        VECTOR_TOKEN=os.getenv("VECTOR_TOKEN", ""),
        REDIS_URL=os.getenv("REDIS_URL", ""),
        REDIS_TOKEN=os.getenv("REDIS_TOKEN", ""),
        MINIO_ENDPOINT=os.getenv("MINIO_ENDPOINT", "localhost:9000"),
        MINIO_ACCESS_KEY=os.getenv("MINIO_ACCESS_KEY", ""),
        MINIO_SECRET_KEY=os.getenv("MINIO_SECRET_KEY", ""),
        MINIO_BUCKET=os.getenv("MINIO_BUCKET", "acpia-evidence"),
        NIM_BASE_URL=os.getenv("NIM_BASE_URL", "https://integrate.api.nvidia.com/v1"),
        NIM_API_KEY=os.getenv("NIM_API_KEY", ""),
        CORS_ORIGINS=os.getenv("CORS_ORIGINS", "http://localhost:8000"),
        MAX_CONCURRENT_AGENTS=int(os.getenv("MAX_CONCURRENT_AGENTS", "8")),
        AGENT_TIMEOUT_SECONDS=int(os.getenv("AGENT_TIMEOUT_SECONDS", "300")),
        MAX_UPLOAD_SIZE_MB=int(os.getenv("MAX_UPLOAD_SIZE_MB", "100")),
        API_KEY=os.getenv("API_KEY", ""),
    )

    # Validate required credentials in production
    if not settings.DEBUG:
        missing = []
        if not settings.POSTGRES_PASSWORD:
            missing.append("POSTGRES_PASSWORD")
        if not settings.NEO4J_PASSWORD:
            missing.append("NEO4J_PASSWORD")
        if not settings.MINIO_ACCESS_KEY:
            missing.append("MINIO_ACCESS_KEY")
        if not settings.MINIO_SECRET_KEY:
            missing.append("MINIO_SECRET_KEY")
        if not settings.NIM_API_KEY:
            missing.append("NIM_API_KEY")
        if missing:
            raise ValueError(f"Missing required env vars in production: {', '.join(missing)}")

    return settings
