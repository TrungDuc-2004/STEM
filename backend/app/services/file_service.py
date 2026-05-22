from datetime import datetime, timezone
from typing import Any

from fastapi import UploadFile

from app.core.config import settings
from app.core.mongo import ensure_database_ready
from app.models.base import mongo_dump
from app.models.document_model import DocumentModel
from app.models.enums import EntityType
from app.models.storage import DocumentContent, DocumentMetadata, StemInfo, StorageInfo
from app.repositories.learning_repository import ConceptRepository, DocumentRepository, SubjectRepository, TopicRepository
from app.services.learning_service import LearningService
from app.services.storage_service import StorageService
from app.services.sync_service import safe_auto_sync
from app.utils.object_key import build_stem_object_key


class FileService:
    def __init__(self) -> None:
        self.storage = StorageService()
        self.learning = LearningService()
        self.subjects = SubjectRepository()
        self.topics = TopicRepository()
        self.concepts = ConceptRepository()
        self.documents = DocumentRepository()

    async def upload_entity_file(
        self,
        *,
        file: UploadFile,
        entity_type: EntityType,
        map_id: str,
    ) -> dict[str, Any]:
        await ensure_database_ready()

        if entity_type == EntityType.subjects:
            class_doc, entity = await self.learning.resolve_class_for_subject(map_id)
            repo = self.subjects
        elif entity_type == EntityType.topics:
            class_doc, entity = await self.learning.resolve_class_for_topic(map_id)
            repo = self.topics
        elif entity_type == EntityType.concepts:
            class_doc, entity = await self.learning.resolve_class_for_concept(map_id)
            repo = self.concepts
        else:
            raise ValueError("Use /upload-document for documents")

        object_key = build_stem_object_key(
            class_name=class_doc["name"],
            entity_type=entity_type,
            entity_name=entity["name"],
            original_filename=file.filename,
        )
        etag, size = await self.storage.upload_file(file=file, object_key=object_key)
        updated = await repo.update_by_map_id(map_id, {"filePath": object_key})
        sync_result = await safe_auto_sync(entity_type.value, map_id)
        return {
            "entityType": entity_type.value,
            "map_id": map_id,
            "className": class_doc["name"],
            "entityName": entity["name"],
            "filePath": object_key,
            "storage": StorageInfo(bucket=settings.MINIO_BUCKET, objectKey=object_key, etag=etag).model_dump(),
            "updatedAt": updated.get("updatedAt") if updated else None,
            "sync": sync_result,
        }

    async def upload_document(
        self,
        *,
        file: UploadFile,
        map_id: str,
        title: str,
        conceptMapId: str,
        typedocs: str,
        description: str | None = None,
        keysearch: str | None = None,
    ) -> dict[str, Any]:
        await ensure_database_ready()

        context = await self.learning.resolve_document_context(conceptMapId)
        class_doc = context["class"]

        object_key = build_stem_object_key(
            class_name=class_doc["name"],
            entity_type=EntityType.documents,
            entity_name=title,
            original_filename=file.filename,
        )
        etag, size = await self.storage.upload_file(file=file, object_key=object_key)
        now = datetime.now(timezone.utc)

        # Hiện tại chưa có đăng nhập/token nên backend tự gán user mặc định.
        # Sau này có auth thì thay AUTO_USER_ID bằng user_id lấy từ JWT/session.
        auto_user_id = "USER_001"
        auto_language = "vi"

        model = DocumentModel(
            map_id=map_id,
            title=title,
            description=description,
            keysearch=keysearch,
            conceptMapId=conceptMapId,
            typedocs=typedocs,
            metadata=DocumentMetadata(
                sourceName=None,
                sourceUrl=None,
                originalFileName=file.filename or "uploaded-file",
                mimeType=file.content_type or "application/octet-stream",
                fileSizeBytes=size,
                language=auto_language,
                collectedAt=now,
                licenseNote=None,
            ),
            storage=StorageInfo(bucket=settings.MINIO_BUCKET, objectKey=object_key, etag=etag),
            content=DocumentContent(),
            stemInfo=StemInfo(),
            status="active",
            createdBy=auto_user_id,
            updatedBy=auto_user_id,
            createdAt=now,
            updatedAt=now,
        )
        created = await self.documents.insert_one(mongo_dump(model))
        created["sync"] = await safe_auto_sync("documents", created["map_id"])
        return created

    async def get_presigned_document_url(self, map_id: str, expires_seconds: int = 3600) -> dict[str, Any] | None:
        await ensure_database_ready()

        doc = await self.documents.find_by_map_id(map_id)
        if not doc:
            return None
        object_key = doc["storage"]["objectKey"]
        return {
            "objectKey": object_key,
            "url": self.storage.get_presigned_url(object_key, expires_seconds),
            "expiresSeconds": expires_seconds,
        }
