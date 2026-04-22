from fastapi import FastAPI
from app.database import engine

app = FastAPI(title="CodeRunner API")

@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        pass

@app.get("/health")
async def health():
    return {"status": "ok", "service": "coderunner"}