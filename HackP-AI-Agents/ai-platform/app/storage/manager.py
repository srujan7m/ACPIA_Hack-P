"""
Storage Manager — Initializes and manages all 6 database connections
"""

import logging
from typing import Optional
from app.config import Settings

from app.storage.postgresql import PostgresStorage
from app.storage.mongodb import MongoStorage
from app.storage.neo4j_client import Neo4jStorage
from app.storage.qdrant_client import VectorStorage
from app.storage.redis_client import RedisStorage
from app.storage.minio_client import MinioStorage

logger = logging.getLogger(__name__)


class StorageManager:
    """Manages all 6 database connections."""

    def __init__(self, settings: Settings):
        self.settings = settings
        self.postgres: Optional[PostgresStorage] = None
        self.mongo: Optional[MongoStorage] = None
        self.neo4j: Optional[Neo4jStorage] = None
        self.vector: Optional[VectorStorage] = None
        self.redis: Optional[RedisStorage] = None
        self.minio: Optional[MinioStorage] = None

    async def connect(self):
        """Initialize all database connections."""
        logger.info("Connecting to databases...")

        self.postgres = PostgresStorage(self.settings)
        await self.postgres.connect()
        logger.info("PostgreSQL connected")

        self.mongo = MongoStorage(self.settings)
        for attempt in range(3):
            try:
                await self.mongo.connect()
                logger.info("MongoDB connected")
                break
            except Exception as e:
                if attempt < 2:
                    logger.warning("MongoDB attempt %d failed (%s), retrying...", attempt + 1, e)
                    import asyncio
                    await asyncio.sleep(3)
                else:
                    logger.warning("MongoDB unavailable after 3 attempts — findings will use in-memory fallback")
                    self.mongo = None

        self.neo4j = Neo4jStorage(self.settings)
        await self.neo4j.connect()
        logger.info("Neo4j connected")

        self.vector = VectorStorage(self.settings)
        await self.vector.connect()
        logger.info("Upstash Vector connected")

        self.redis = RedisStorage(self.settings)
        await self.redis.connect()
        logger.info("Redis connected")

        self.minio = MinioStorage(self.settings)
        await self.minio.connect()
        logger.info("MinIO connected")

    async def disconnect(self):
        """Close all database connections."""
        if self.postgres:
            await self.postgres.disconnect()
        if self.mongo:
            await self.mongo.disconnect()
        if self.neo4j:
            await self.neo4j.disconnect()
        if self.vector:
            self.vector.client.close()
        if self.redis:
            await self.redis.disconnect()
        if self.minio:
            await self.minio.disconnect()
        logger.info("All databases disconnected.")
