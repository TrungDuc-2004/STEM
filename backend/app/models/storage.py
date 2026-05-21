from datetime import datetime
from pydantic import BaseModel, Field


class DocumentMetadata(BaseModel):
    sourceName: str | None = None
    sourceUrl: str | None = None
    originalFileName: str
    mimeType: str
    fileSizeBytes: int | None = None
    language: str = "vi"
    collectedAt: datetime | None = None
    licenseNote: str | None = None


class StorageInfo(BaseModel):
    provider: str = "minio"
    bucket: str
    objectKey: str
    etag: str | None = None


class DocumentContent(BaseModel):
    summary: str | None = None
    tableOfContents: list[str] = Field(default_factory=list)
    hasImages: bool = False
    hasTables: bool = False
    hasExercises: bool = False
    hasAnswerKey: bool = False


class StemInfo(BaseModel):
    stemProblem: str | None = None
    stemProduct: str | None = None
    science: list[str] = Field(default_factory=list)
    technology: list[str] = Field(default_factory=list)
    engineering: list[str] = Field(default_factory=list)
    math: list[str] = Field(default_factory=list)
