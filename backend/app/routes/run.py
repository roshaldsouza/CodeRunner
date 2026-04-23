from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from app.database import get_db
from app.worker.run_service import create_run

router = APIRouter(prefix="/run", tags=["run"])

# pydantic model for request validation
class RunRequest(BaseModel):
    code: str
    language: str = "python"

# pydantic model for response shape
class RunResponse(BaseModel):
    id: str
    stdout: str | None
    stderr: str | None
    exit_code: int | None
    execution_time_ms: float | None
    status: str

    class Config:
        from_attributes = True


@router.post("/", response_model=RunResponse)
async def run_code(request: RunRequest, db: AsyncSession = Depends(get_db)):
    """
    Accepts code, executes it in a sandbox,
    saves result to DB, returns execution details.
    """
    run = await create_run(code=request.code, db=db)
    return run