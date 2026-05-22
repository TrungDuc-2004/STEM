from datetime import datetime
from typing import Any
from pydantic import BaseModel

from app.models.enums import EntityType
from app.models.storage import DocumentMetadata, StorageInfo


class EntityFileUploadResponse(BaseModel):
    entityType: EntityType
    map_id: str
    className: str
    entityName: str
    filePath: str
    storage: StorageInfo
    updatedAt: datetime | None = None
    sync: dict[str, Any] | None = None


class DocumentUploadResponse(BaseModel):
    id: str | None = None
    map_id: str
    title: str
    conceptMapId: str
    typedocs: str
    metadata: DocumentMetadata
    storage: StorageInfo
    status: str
    createdBy: str
    updatedBy: str
    createdAt: datetime
    updatedAt: datetime
    sync: dict[str, Any] | None = None


class PresignedUrlResponse(BaseModel):
    objectKey: str
    url: str
    expiresSeconds: int
