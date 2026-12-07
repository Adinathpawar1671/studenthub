import os
import subprocess
import sys
from pathlib import Path


def resolve_python() -> str:
    if sys.prefix != sys.base_prefix:
        return sys.executable
    root = Path(__file__).resolve().parent
    candidates = [
        root / "backend" / ".venv" / "bin" / "python",
        root / "backend" / ".venv" / "Scripts" / "python.exe",
        root / ".venv" / "bin" / "python",
        root / ".venv" / "Scripts" / "python.exe",
    ]
    for candidate in candidates:
        if candidate.is_file():
            return str(candidate)
    return sys.executable


if __name__ == '__main__':
    root = Path(__file__).resolve().parent
    python_exe = resolve_python()
    host = os.getenv("HOST", "0.0.0.0" if os.getenv("PORT") else "127.0.0.1")
    port = os.getenv("PORT", "8000")
    cmd = [python_exe, '-m', 'uvicorn', 'backend.main:app', '--host', host, '--port', port]
    if os.getenv("PORT"):
        cmd.extend(['--proxy-headers', '--forwarded-allow-ips', '*'])
    subprocess.check_call(cmd, cwd=root)
