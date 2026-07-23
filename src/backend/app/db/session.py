from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from src.backend.app.db.engine import sync_engine, async_engine

sync_session = sessionmaker(
    bind=sync_engine, 
    autocommit=False, 
    future=True, 
    expire_on_commit=False)

async_session = async_sessionmaker(
    bind=async_engine, 
    autocommit=False, 
    future=True,
    expire_on_commit=False)

def get_sync_db():
    db = sync_session()
    try:
        yield db
    finally:
        db.close()
    
def get_async_db():
    db = async_session()
    try:
        yield db
    finally:
        db.close()