from datetime import timedelta

from fastapi import UploadFile

from app.core.config import settings
from app.core.minio_client import ensure_bucket_exists, get_minio_client


class StorageService:
    def __init__(self) -> None:
        ensure_bucket_exists()
        self.client = get_minio_client()

    async def upload_file(self, *, file: UploadFile, object_key: str) -> tuple[str | None, int]:
        await file.seek(0)
        size = 0
        chunks: list[bytes] = []
        while True:
            chunk = await file.read(1024 * 1024)
            if not chunk:
                break
            size += len(chunk)
            chunks.append(chunk)

        from io import BytesIO

        data = BytesIO(b"".join(chunks))
        result = self.client.put_object(
            bucket_name=settings.MINIO_BUCKET,
            object_name=object_key,
            data=data,
            length=size,
            content_type=file.content_type or "application/octet-stream",
        )
        return result.etag, size

    def get_presigned_url(self, object_key: str, expires_seconds: int = 3600) -> str:
        return self.client.presigned_get_object(
            bucket_name=settings.MINIO_BUCKET,
            object_name=object_key,
            expires=timedelta(seconds=expires_seconds),
        )
