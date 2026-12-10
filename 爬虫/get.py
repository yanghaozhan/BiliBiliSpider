import requests
import re
import json
import subprocess
import os
import time

# ================= 下面开始真正的下载逻辑 =================

# 1. 伪装成浏览器
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    #身份证，说明你是谷歌浏览器
    'Referer': 'https://www.bilibili.com/'
    #从主页点击进来的
}

# 2. 填入我们要下载的 B站视频 BV 号
bvid = "BV1ecWo6GEcS"  # 你可以换成任何你想下载的视频 BV 号

print(f"正在查询视频 {bvid} 的信息...")
info_url = f"https://api.bilibili.com/x/web-interface/view?bvid={bvid}"
resp = requests.get(info_url, headers=headers).json()

title = resp['data']['title']
cid = resp['data']['cid']
print(f"找到视频：{title}，cid：{cid}")

print("正在获取音视频下载地址...")
play_url = f"https://api.bilibili.com/x/player/playurl?bvid={bvid}&cid={cid}&qn=80&fnval=4048"
play_resp = requests.get(play_url, headers=headers).json()

# 提取视频和音频的真实地址
video_url = play_resp['data']['dash']['video'][0]['baseUrl']
audio_url = play_resp['data']['dash']['audio'][0]['baseUrl']

# 清理文件名中的非法字符
safe_title = re.sub(r'[\\/:*?"<>|]', '_', title)
video_file = f"{safe_title}_video.mp4"
audio_file = f"{safe_title}_audio.m4a"
final_file = f"{safe_title}_最终版.mp4"

print("开始下载视频流...")
with requests.get(video_url, headers=headers, stream=True) as r:
    with open(video_file, 'wb') as f:
        for chunk in r.iter_content(chunk_size=1024*1024):
            f.write(chunk)

print("开始下载音频流...")
with requests.get(audio_url, headers=headers, stream=True) as r:
    with open(audio_file, 'wb') as f:
        for chunk in r.iter_content(chunk_size=1024*1024):
            f.write(chunk)

print("正在使用 FFmpeg 合并音视频...")
cmd = [
    "ffmpeg", "-y",
    "-i", video_file,
    "-i", audio_file,
    "-c", "copy",
    final_file
]
subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

# 清理临时文件
os.remove(video_file)
os.remove(audio_file)

print(f"🎉 大功告成！视频已保存为：{final_file}")