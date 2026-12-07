import subprocess
import sys
from pathlib import Path
if __name__ == '__main__':
    subprocess.check_call([sys.executable, '-m', 'uvicorn', 'backend.main:app', '--host', '127.0.0.1', '--port', '8000'], cwd=Path(__file__).resolve().parent)
