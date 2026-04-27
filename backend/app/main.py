from fastapi import FastAPI
from app.database import Base
from app.database import engine
from app.routes.run import router as run_router

app = FastAPI(title="CodeRunner API")

@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        # Ensure core tables exist even if Alembic revisions are empty.
        await conn.run_sync(Base.metadata.create_all)

app.include_router(run_router)

@app.get("/health")
async def health():
    return {"status": "ok", "service": "coderunner"}