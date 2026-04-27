import json
import time
import uuid
from datetime import datetime

from app.redis_client import redis_client
from app.config import QUEUE_KEY
from app.worker.executor import execute_code

# direct DB access using psycopg2 (sync) since worker is not async
import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

def get_db_connection():
    return psycopg2.connect(os.getenv("SYNC_DATABASE_URL").replace(
        "postgresql+psycopg2://", "postgresql://"
    ))

def save_result(run_id: str, code: str, result: dict):
    """Save execution result directly to PostgreSQL."""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        UPDATE runs
        SET stdout = %s,
            stderr = %s,
            exit_code = %s,
            execution_time_ms = %s,
            status = %s
        WHERE id = %s
    """, (
        result["stdout"],
        result["stderr"],
        result["exit_code"],
        result["execution_time_ms"],
        result["status"],
        run_id
    ))
    conn.commit()
    cur.close()
    conn.close()

def process_job(job: dict):
    """Execute code and save result."""
    run_id = job["run_id"]
    code = job["code"]

    print(f"[worker] processing run {run_id}")
    result = execute_code(code)
    save_result(run_id, code, result)
    print(f"[worker] done {run_id} in {result['execution_time_ms']}ms")

def run_worker():
    """Main worker loop — blocks waiting for jobs."""
    print("[worker] started, waiting for jobs...")

    while True:
        try:
            # BRPOP blocks until a job appears in the queue
            # timeout=0 means wait forever
            item = redis_client.brpop(QUEUE_KEY, timeout=0)

            if item:
                _, job_json = item
                job = json.loads(job_json)
                process_job(job)

        except Exception as e:
            print(f"[worker] error: {e}")
            time.sleep(1)  # wait before retrying on error

if __name__ == "__main__":
    run_worker()