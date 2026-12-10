from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import subprocess

# 因为你的下载逻辑在 get.py 里，为了不让 api.py 太长，我们可以把下载逻辑封装成一个函数。
# 这里为了演示，我直接把你 get.py 里的核心逻辑搬过来：

from app.bili_downloader import run_download # 假设你把下载逻辑封装进了这个文件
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
async def download_video(request: DownloadRequest):
    print(f"收到前端的下载请求: {request.url}")
    
    # 调用你的下载函数
    try:
        # 注意：你原来的黑框代码里用了 input()，在 API 里不能用 input！
        # 必须把用户输入的 URL 变成函数的参数传进去。
        # 你的代码需要改造成：run_download(url) -> 返回成功或失败
        result = run_download(request.url) 
        
        if result["status"] == "success":
            return {"code": 200, "message": "下载成功", "file_path": result["file"]}
        else:
            raise HTTPException(status_code=500, detail=result["message"])
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)