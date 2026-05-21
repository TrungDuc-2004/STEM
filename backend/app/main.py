from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.core.config import settings
from app.core.mongo import close_mongo_client, ensure_database_ready


@asynccontextmanager
async def lifespan(app: FastAPI):
    await ensure_database_ready()
    yield
    await close_mongo_client()


app = FastAPI(title=settings.APP_NAME, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix=settings.API_PREFIX)


@app.get("/")
async def root() -> dict:
    return {"message": "STEM FastAPI backend is running", "docs": "/docs"}
