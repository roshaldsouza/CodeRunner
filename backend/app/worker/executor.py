import subprocess
import tempfile
import os
import time

def execute_code(code: str, timeout: int = 5) -> dict:
    """
    Writes code to a temp file, runs it in a subprocess,
    captures stdout/stderr, and measures execution time.
    """

    # write user code to a temporary file
    # we use a temp file instead of passing code directly
    # because subprocess needs a file path to execute
    with tempfile.NamedTemporaryFile(
        mode="w",
        suffix=".py",
        delete=False
    ) as f:
        f.write(code)
        temp_path = f.name

    try:
        start = time.perf_counter()

        result = subprocess.run(["python", temp_path],
            capture_output=True,   # captures stdout and stderr
            text=True,             # returns strings, not bytes
            timeout=timeout        # kills process after N seconds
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

    finally:
        # always clean up the temp file
        os.unlink(temp_path)