# B 站视频解析与下载工具

![1796950661304](image/readme/1796950661304.png)

这是一个在本机运行的视频解析与下载项目。前端使用 Vue 3 和 Vite，后端使用 FastAPI；后端通过 requests 请求 B 站接口，使用 FFmpeg 合并视频流与音频流。

> 请仅下载你有权保存的视频，并遵守 B 站相关规则及内容版权要求。

## 功能

- 在网页中粘贴包含 BV 号的 B 站视频链接。
- 后端请求视频信息和可用的视频、音频流。
- 使用 FFmpeg 合并音视频，输出 MP4 文件。
- 下载请求由本机 FastAPI 服务处理。
- 后端可直接提供构建后的前端页面。

当前后端使用固定的清晰度参数请求视频流，没有前端清晰度或帧率选项。

## 项目结构

```text
爬虫/
├── backend/
│   ├── .env               # 本机 Cookie 配置，不提交到 Git
│   ├── .env.example       # Cookie 配置模板，可提交
│   ├── main.py            # 后端启动入口
│   ├── requirements.txt   # Python 后端依赖
│   ├── pythonzip/         # Python 3.13 便携运行环境和依赖
│   ├── api.py             # FastAPI 接口和静态前端服务
│   ├── get.py             # B 站请求、下载和 FFmpeg 合并
│   └── static/            # Vue 构建后的前端文件
├── frontend/
│   ├── src/               # Vue 页面源码
│   ├── package.json
│   └── vite.config.js
├── b站视频下载/            # 本机下载目录，不提交到 Git
└── readme.md
```

## 环境要求

- Python 3.13（用于安装或更新 pythonzip 中的依赖）
- Node.js 和 npm
- FFmpeg，并确保 ffmpeg 命令可在 PowerShell 中运行
- 可访问视频所需的 B 站 Cookie

检查 FFmpeg 是否可用：

```powershell
ffmpeg -version
```

## 配置 B 站 Cookie

在 backend 目录中创建 .env 文件，与 get.py 放在同一层，内容为一行：

```text
BILIBILI_COOKIE=在这里填写你自己的Cookie
```

backend/.env.example 是不含真实 Cookie 的模板。可以复制后改名为 .env，再填入自己的 Cookie。真实 Cookie 属于登录凭证，请勿贴到聊天、截图、README 或 GitHub；.gitignore 会忽略 backend/.env，但会保留 backend/.env.example。

如果 Cookie 失效，请重新登录 B 站并更新 backend/.env。

## 安装后端依赖

在项目根目录打开 PowerShell：

```powershell
py -3.13 -m pip install -r .\backend\requirements.txt --target .\backend\pythonzip\Lib\site-packages
```

pythonzip 是 Python 3.13 的嵌入式运行环境，本身不带 pip。上面的命令使用系统安装的 Python 3.13，将依赖安装到 backend/pythonzip/Lib/site-packages；python313._pth 已配置从该目录加载依赖。

## 启动开发环境

### 1. 启动后端

在项目根目录的 PowerShell 窗口运行：

```powershell
& .\backend\pythonzip\python.exe .\backend\main.py
```

后端地址：

- 前端页面（构建后）：http://127.0.0.1:9999/
- FastAPI 接口文档：http://127.0.0.1:9999/docs

### 2. 启动前端开发服务器

另开一个 PowerShell 窗口：

```powershell
cd .\frontend
npm install
npm run dev
```

Vite 会启动开发服务器，通常地址为 http://127.0.0.1:8888/。使用开发服务器时，后端窗口也要保持运行。

## 构建前端并由后端提供页面

在项目根目录运行：

```powershell
cd .\frontend
npm install
npm run build
```

Vite 会将构建结果写入 backend/static/。之后从项目根目录启动后端：

```powershell
& .\backend\pythonzip\python.exe .\backend\main.py
```

打开 http://127.0.0.1:9999/ 即可使用构建后的页面。每次修改前端后，重新运行 npm run build。

## 下载结果

当前代码中的 save_dir 是相对路径 b站视频下载。启动脚本会先切换到项目根目录，因此用爬虫启动.bat 启动时，MP4 会保存到：

```text
D:\ZhuoMian\Python\爬虫\b站视频下载
```

下载过程中会在该目录创建视频和音频临时文件；合并成功后会删除临时文件，只保留最终版 MP4。若从其他工作目录直接运行 Python，下载目录也会相对那个工作目录生成。

## API 接口

前端向后端发送：

```http
POST /api/download
Content-Type: application/json
```

请求内容：

```json
{
  "url": "https://www.bilibili.com/video/BV..."
}
```

成功时，后端返回下载文件路径；出错时返回错误详情。

## 常见问题

### 提示缺少 BILIBILI_COOKIE

确认 .env 文件放在 backend 目录，并且其中包含非空的 BILIBILI_COOKIE 配置。

### 提示找不到 FFmpeg

在 PowerShell 运行 ffmpeg -version。如果命令找不到，需要安装 FFmpeg，并把包含 ffmpeg.exe 的目录加入 Windows PATH。

### 页面打不开

确认后端启动窗口没有报错，并访问 http://127.0.0.1:9999/。如果使用 npm run dev，访问 Vite 显示的地址（默认是 http://127.0.0.1:8888/）。

### 9999 端口已被占用

通常表示已有一个后端实例在运行。关闭旧的后端窗口，或继续使用已经运行的服务。
