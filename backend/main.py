from pathlib import Path
import sys

import uvicorn


BACKEND_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BACKEND_DIR))

from api import app


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=9999)
