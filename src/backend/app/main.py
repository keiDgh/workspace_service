from fastapi import FastAPI
from contextlib import asynccontextmanager

from src.backend.app.settings.config import settings
from src.backend.app.db.engine import async_engine
from src.backend.app.db.base import Base

from src.backend.app.routers.auth import router as auth_router
from src.backend.app.routers.users import router as users_router
from src.backend.app.routers.roles import router as roles_router
from src.backend.app.routers.documents import router as doc_router

from src.backend.scripts.seed_data import seed_data

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    await seed_data()
    yield
    await async_engine.dispose()


app = FastAPI(title=settings.app_name, lifespan=lifespan)

app.include_router(auth_router, prefix="/auth", tags=["auth"])
app.include_router(users_router, prefix="/users", tags=["users"])
app.include_router(roles_router, prefix="/roles", tags=["roles"])
app.include_router(doc_router, prefix="/documents", tags=["documents"])