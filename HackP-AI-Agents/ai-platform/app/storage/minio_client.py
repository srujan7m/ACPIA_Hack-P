"""
MinIO Storage — Evidence file storage
"""

import asyncio
from minio import Minio
from minio.error import S3Error
from typing import Optional, List, Dict
from io import BytesIO
from app.config import Settings


class MinioStorage:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.client: Optional[Minio] = None

    async def connect(self):
        self.client = Minio(
            self.settings.MINIO_ENDPOINT,
            access_key=self.settings.MINIO_ACCESS_KEY,
            secret_key=self.settings.MINIO_SECRET_KEY,
            secure=False,
        )
        if not self.client.bucket_exists(self.settings.MINIO_BUCKET):
            self.client.make_bucket(self.settings.MINIO_BUCKET)

    async def disconnect(self):
        pass

    def _object_name(self, investigation_id: str, file_path: str) -> str:
        return f"{investigation_id}/{file_path}"

    async def upload_file(self, investigation_id: str, file_path: str, data: bytes, content_type: str = "application/octet-stream"):
        object_name = self._object_name(investigation_id, file_path)
        await asyncio.to_thread(
            self.client.put_object,
            self.settings.MINIO_BUCKET,
            object_name,
            BytesIO(data),
            length=len(data),
            content_type=content_type,
        )

    async def download_file(self, investigation_id: str, file_path: str) -> Optional[bytes]:
        object_name = self._object_name(investigation_id, file_path)
        try:
            response = await asyncio.to_thread(
                self.client.get_object, self.settings.MINIO_BUCKET, object_name
            )
            data = response.read()
            response.close()
            response.release_conn()
            return data
        except S3Error:
            return None

    async def list_files(self, investigation_id: str, prefix: str = "") -> List[Dict]:
        full_prefix = f"{investigation_id}/{prefix}" if prefix else investigation_id
        objects = await asyncio.to_thread(
            self.client.list_objects,
            self.settings.MINIO_BUCKET,
            prefix=full_prefix,
            recursive=True,
        )
        return [
            {
                "name": obj.object_name.replace(f"{investigation_id}/", ""),
                "size": obj.size,
                "last_modified": obj.last_modified.isoformat() if obj.last_modified else None,
            }
            for obj in objects
        ]

    async def delete_file(self, investigation_id: str, file_path: str):
        object_name = self._object_name(investigation_id, file_path)
        await asyncio.to_thread(
            self.client.remove_object, self.settings.MINIO_BUCKET, object_name
        )

    async def get_presigned_url(self, investigation_id: str, file_path: str, expires: int = 3600) -> Optional[str]:
        object_name = self._object_name(investigation_id, file_path)
        try:
            return await asyncio.to_thread(
                self.client.presigned_get_object,
                self.settings.MINIO_BUCKET,
                object_name,
                expires=expires,
            )
        except S3Error:
            return None
