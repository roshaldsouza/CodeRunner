import subprocess
import tempfile
import os
import time
import sys

def get_preexec_fn(memory_limit_mb: int = 64):
    """
    Returns a function that sets resource limits.
    This runs INSIDE the child process before exec.
    Only works on Linux/Mac - not Windows.
    """
    if sys.platform == "win32":
        return None  # resource module doesn't exist on Windows

    import resource

    def limit_resources():
        # max memory in bytes
        memory_bytes = memory_limit_mb * 1024 * 1024
        resource.setrlimit(resource.RLIMIT_AS, (memory_bytes, memory_bytes))

        # max CPU time in seconds
        resource.setrlimit(resource.RLIMIT_CPU, (5, 5))

    return limit_resources


def execute_code(code: str, timeout: int = 5, memory_limit_mb: int = 64) -> dict:
    with tempfile.NamedTemporaryFile(
        mode="w",
        suffix=".py",
        delete=False
    ) as f:
        f.write(code)
        temp_path = f.name

    try:
        start = time.perf_counter()

        result = subprocess.run(
            ["python", temp_path],
            capture_output=True,
            text=True,
            timeout=timeout,
            preexec_fn=get_preexec_fn(memory_limit_mb)  # ← sandbox
        )

        end = time.perf_counter()
        execution_time_ms = (end - start) * 1000

        return {
            "stdout": result.stdout,
            "stderr": result.stderr,
            "exit_code": result.returncode,
            "execution_time_ms": round(execution_time_ms, 3),
            "status": "success" if result.returncode == 0 else "error"
        }

    except subprocess.TimeoutExpired:
        return {
            "stdout": "",
            "stderr": "Execution timed out",
            "exit_code": -1,
            "execution_time_ms": timeout * 1000,
            "status": "timeout"
        }

    except MemoryError:
        return {
            "stdout": "",
            "stderr": "Memory limit exceeded",
            "exit_code": -1,
            "execution_time_ms": 0,
            "status": "memory_limit"
        }

    finally:
        os.unlink(temp_path)