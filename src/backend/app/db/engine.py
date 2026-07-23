from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import create_async_engine

from src.backend.app.settings.config import settings

sync_engine = create_engine(
    url=settings.sync_database_url, 
    pool_size=5,
    max_overflow=10, 
    echo=False, 
    pool_timeout=30,
    pool_recycle=1800
)

async_engine = create_async_engine(
    url=settings.async_database_url, 
    pool_size=5,
    max_overflow=10, 
    echo=False, 
    pool_timeout=30,
    pool_recycle=1800
)