import requests; import re; import json; import subprocess; import os; import time
from pathlib import Path




# requests会自动帮我们生成请求行
# get是response.get   url在参数里面   协议版本会自动补充
    #身份证，说明你是谷歌浏览器    #从主页点击进来的，b站不喜欢被别的网站白嫖


def extract_bvid(url):
    match = re.search(r'(BV[a-zA-Z0-9]{10})', url)#r"的意思是后面为纯文本
    if match:
        return match.group(1)
    else:
        return None # 没找到，说明输入的链接有问题

def load_bilibili_cookie():
    # 把原来的 parents[1] 改成 parents[0] 或者 parent
    # 意思是：找当前文件所在的同级目录下的 .env
    env_path = Path(__file__).resolve().parent / ".env" 
    
    if not env_path.is_file():
        return ""
        
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        # 跳过空行和注释行
        if not line or line.startswith("#"):
            continue
        
        # 按照等号分割
        name, separator, value = line.partition("=")
        
        # 匹配键名
        if separator and name.strip() == "BILIBILI_COOKIE":
            # 去掉值两边的引号（单引号或双引号）并返回
            return value.strip().strip("'").strip('"')
            
    return ""


def run_download(user_input: str) -> dict:
    bvid = extract_bvid(user_input)
    if not bvid:
        raise ValueError("没有从链接中找到 BV 号")
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Referer': 'https://www.bilibili.com/',}
    cookie = load_bilibili_cookie()
    if not cookie:
        raise RuntimeError("项目根目录 .env 中缺少 BILIBILI_COOKIE")
    headers["Cookie"] = cookie

    #拿到视频cid，cid是页面某个元素的房间号
    info_url = f"https://api.bilibili.com/x/web-interface/view?bvid={bvid}"
    resp = requests.get(info_url, headers=headers).json()
    title = resp['data']['title']
    cid = resp['data']['cid']
    play_url = f"https://api.bilibili.com/x/player/playurl?bvid={bvid}&cid={cid}&qn=80&fnval=4048"




    # 提取视频和音频的真实地址
    play_resp = requests.get(play_url, headers=headers).json()
    video_url = play_resp['data']['dash']['video'][0]['baseUrl']
    audio_url = play_resp['data']['dash']['audio'][0]['baseUrl']
    # 清理文件名中的非法字符
    safe_title = re.sub(r'[\\/:*?"<>|]', '_', title)

    save_dir = r"b站视频下载"

    # 2. 如果电脑上没有这个文件夹，自动帮你建一个
    if not os.path.exists(save_dir):
        os.makedirs(save_dir)

    #设置保存路径，os.path.join 拼接路径, mp4为纯视频，m4a为音频文件
    video_file = os.path.join(save_dir, f"{safe_title}_video.mp4")
    audio_file = os.path.join(save_dir, f"{safe_title}_audio.m4a")
    final_file = os.path.join(save_dir, f"{safe_title}_最终版.mp4")




    print("开始下载视频流...")

    # 第一层：打开网络水管 r，r为迭代器，r每跑一下，f就接一下
    with requests.get(video_url, headers=headers, stream=True) as r:
        
        # 第二层（缩进）：在水管里面，打开水桶 f
        with open(video_file, 'wb') as f:   #open(文件路径, 打开模式),把open函数简称为f
            
            # 第三层（再缩进）：在水桶里面，开始循环接水
            for chunk in r.iter_content(chunk_size=1024*1024*5):
                
                # 第四层（再缩进）：把接到的水倒进去
                f.write(chunk)



    print("开始下载音频流...")
    with requests.get(audio_url, headers=headers, stream=True) as r:
        with open(audio_file, 'wb') as f:
            for chunk in r.iter_content(chunk_size=1024*1024*5):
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
    return {"file_path": final_file}