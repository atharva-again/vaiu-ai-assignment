from contextlib import asynccontextmanager

from fastapi import FastAPI

from src.api.routes import router
from src.db.connection import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(title="VAIU Voice Agent API", lifespan=lifespan)
app.include_router(router)
