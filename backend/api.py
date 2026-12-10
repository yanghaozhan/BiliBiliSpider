from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import subprocess
from pathlib import Path
from fastapi.staticfiles import StaticFiles

# 因为你的下载逻辑在 get.py 里，为了不让 api.py 太长，我们可以把下载逻辑封装成一个函数。
# 这里为了演示，我直接把你 get.py 里的核心逻辑搬过来：

from get import run_download
# 如果还没封装，你可以在 api.py 里直接 import 你的 get.py 里的函数

app = FastAPI()

# 允许前端跨域访问（极其重要！不然前端的网页连不上后端）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 定义前端传过来的数据格式
class DownloadRequest(BaseModel):
    url: str


@app.post("/api/download")
def download_video(request: DownloadRequest):  # 把 async 删掉
    print(f"收到前端的下载请求: {request.url}")
    try:
        result = run_download(request.url)
        return {"code": 200, "message": "下载成功", "file_path": result["file_path"]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

frontend_dir = Path(__file__).resolve().parent / "static"
app.mount("/", StaticFiles(directory=frontend_dir, html=True), name="frontend")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=9999)