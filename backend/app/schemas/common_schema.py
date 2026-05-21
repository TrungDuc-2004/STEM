from datetime import datetime
from pydantic import BaseModel, Field


class MongoResponseMixin(BaseModel):
    id: str | None = None


class MessageResponse(BaseModel):
    message: str
