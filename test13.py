import os
import ctypes
import vlc
import time
from moviepy import VideoFileClip

import re

def natural_key(s):
    # 把字串切成數字和非數字部分，數字轉成 int，方便排序
    return [int(text) if text.isdigit() else text.lower() for text in re.split(r'(\d+)', s)]


vlc_path = r"C:\Program Files\VideoLAN\VLC"
os.environ['PATH'] = vlc_path + os.pathsep + os.environ.get('PATH', '')
ctypes.CDLL(vlc_path + r"\libvlc.dll")

player = vlc.MediaPlayer()

video_folder = "./video"

# 篩選資料夾中所有 mp4 檔案
videos = [os.path.join(video_folder, f) for f in os.listdir(video_folder) if f.lower().endswith(".mp4")]
videos.sort(key=natural_key)

print(videos)

for video in videos:
    media = vlc.Media(video)
    player.set_media(media)
    player.play()
    print(f"Playing {video}")
    
    clip = VideoFileClip(video)
    clip.close()
    # 等影片播放完畢
    # 用簡單的方法是根據影片長度等待，或檢查狀態（較穩妥）
    duration = clip.duration  # 毫秒轉秒
    if duration <= 0:
        # 如果抓不到長度，暫停固定時間
        duration = 10
    time.sleep(duration + 1)  # 多等1秒確保播放完

print("All videos played.")
