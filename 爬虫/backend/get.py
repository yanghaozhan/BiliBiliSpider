import requests; import re; import json; import subprocess; import os; import time




# requests会自动帮我们生成请求行
# get是response.get   url在参数里面   协议版本会自动补充
    #身份证，说明你是谷歌浏览器    #从主页点击进来的，b站不喜欢被别的网站白嫖


def extract_bvid(url):
    match = re.search(r'(BV[a-zA-Z0-9]{10})', url)#r"的意思是后面为纯文本
    if match:
        return match.group(1)
    else:
        return None # 没找到，说明输入的链接有问题

def run_download(user_input: str) -> dict:
    bvid = extract_bvid(user_input)
    if not bvid:
        raise ValueError("没有从链接中找到 BV 号")
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Referer': 'https://www.bilibili.com/',}
    cookies = {
        'SESSDATA': '7f6ec29d%2C1812332669%2C4fb24%2Ac2CjD8OLLAVzNSh4Z_wl8EwL15cwOxmZyRg3Vx7-A8JekI4TbV2N8pNG9KkQpOcMqmN0wSVjl6YmFnaEpLWUdpY0Nna3VUQ0tDcEd2NHpoc2NWOC13QjdFVlg2NnZqazlib1I0OUNISHI0elNpWThXaUlrQ01MTmVrVzNCdGpoSnF0V2RzY0ZJcVVnIIEC',
        'bili_jct': 'cc003ead7c5e7f7a03e78462a1a53a81',
        # 下面这三个可以不要，但留着也无所谓
        'buvid3': '8AADB8CF-828A-A19E-D178-68B01A57CAD249838infoc',
        'buvid4': 'F27BC586-A99F-EE76-25BD-D50776B8361E50729-026040112-CxQE8favKQryBUmvX/xxow%3D%3D',
        'DedeUserID': '470199480'
    }

    #拿到视频cid，cid是页面某个元素的房间号
    info_url = f"https://api.bilibili.com/x/web-interface/view?bvid={bvid}"
    resp = requests.get(info_url, headers=headers, cookies=cookies).json()
    title = resp['data']['title']
    cid = resp['data']['cid']
    play_url = f"https://api.bilibili.com/x/player/playurl?bvid={bvid}&cid={cid}&qn=80&fnval=4048"




    # 提取视频和音频的真实地址
    play_resp = requests.get(play_url, headers=headers, cookies=cookies).json()
    video_url = play_resp['data']['dash']['video'][0]['baseUrl']
    audio_url = play_resp['data']['dash']['audio'][0]['baseUrl']
    # 清理文件名中的非法字符
    safe_title = re.sub(r'[\\/:*?"<>|]', '_', title)

    save_dir = r"D:\ZhuoMian\Python\爬虫\mp4"

    # 2. 如果电脑上没有这个文件夹，自动帮你建一个
    if not os.path.exists(save_dir):
        os.makedirs(save_dir)

    #设置保存路径，os.path.join 拼接路径, mp4为纯视频，m4a为音频文件
    video_file = os.path.join(save_dir, f"{safe_title}_video.mp4")
    audio_file = os.path.join(save_dir, f"{safe_title}_audio.m4a")
    final_file = os.path.join(save_dir, f"{safe_title}_最终版.mp4")




    print("开始下载视频流...")

    # 第一层：打开网络水管 r，r为迭代器，r每跑一下，f就接一下
    with requests.get(video_url, headers=headers, stream=True, cookies=cookies) as r:
        
        # 第二层（缩进）：在水管里面，打开水桶 f
        with open(video_file, 'wb') as f:   #open(文件路径, 打开模式),把open函数简称为f
            
            # 第三层（再缩进）：在水桶里面，开始循环接水
            for chunk in r.iter_content(chunk_size=1024*1024*5):
                
                # 第四层（再缩进）：把接到的水倒进去
                f.write(chunk)



    print("开始下载音频流...")
    with requests.get(audio_url, headers=headers, stream=True, cookies=cookies) as r:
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