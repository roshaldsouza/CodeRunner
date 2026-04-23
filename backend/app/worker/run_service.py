import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.run import Run
from app.worker.executor import execute_code


async def create_run(code: str, db: AsyncSession) -> Run:
    """
    Executes code and persists the result to PostgreSQL.
    Returns the saved Run object.
    """

    # generate a unique ID for this run
    run_id = str(uuid.uuid4())

    # execute the code (this is synchronous - we'll make it async in Day 3)
    result = execute_code(code)

    # create the DB record
    run = Run(
        id=run_id,
        code=code,
        stdout=result["stdout"],
        stderr=result["stderr"],
        exit_code=result["exit_code"],
        execution_time_ms=result["execution_time_ms"],
        status=result["status"],
        language="python"
    )

    db.add(run)
    await db.commit()
    await db.refresh(run)

    return run