# example audio file to try:
# URL = "https://storage.googleapis.com/generativeai-downloads/data/hello_are_you_there.pcm"
# !wget -q $URL -O sample.pcm
import asyncio
from pathlib import Path
from google import genai
from google.genai import types
import wave
import time
import pyaudio
import numpy as np
import keyboard
import requests
import os
import ctypes
import vlc
from moviepy import VideoFileClip
import re


import contextlib
import sys

def get_video_duration_silently(video_path):
    # 建立假的輸出接收器
    with open(os.devnull, 'w') as fnull:
        with contextlib.redirect_stdout(fnull), contextlib.redirect_stderr(fnull):
            clip = VideoFileClip(video_path)
            duration = clip.duration
            clip.close()
    return duration


client = genai.Client(api_key="")
model = "gemini-2.0-flash-live-001"

config = types.LiveConnectConfig(
    response_modalities=["AUDIO"],
    speech_config=types.SpeechConfig(
        language_code="cmn-CN",
    )
)
# 音訊播放配置
# 音訊播放配置
p = pyaudio.PyAudio()

# 開啟麥克風輸入流
stream = p.open(
    format=pyaudio.paInt16,  # 16-bit 音訊
    channels=1,  # 單聲道
    rate=16000,  # 取樣率（根據需要調整）
    input=True,  # 來自麥克風的輸入
    frames_per_buffer=1024  # 每個緩衝區的大小
)

# 創建音訊輸出流來播放回應
output_stream = p.open(
    format=pyaudio.paInt16,  # 16-bit 音訊
    channels=1,  # 單聲道
    rate=24000,  # 取樣率
    output=True  # 設定為輸出流
)



# 設定音訊檔案名
OUTPUT_FILE = "mic_input.pcm"

RECORD_SECONDS = 5


def getmp4(audioPath,filePath):
    
    url = "http://140.115.54.90:10166/wav2lip/generate"

    files = {
        "face": open("./img/Kimdodo_512.png", "rb"),
        "audio": open(audioPath, "rb"),
    }

    data = {
        "outfile_name": filePath
    }



    response = requests.post(url, files=files, data=data)

    # 把回傳的二進位檔案存起來
    videoPath ="./video/" + filePath
    with open(videoPath, "wb") as f:
        f.write(response.content)


    # 關閉檔案
    files["face"].close()
    files["audio"].close()


# 捕捉並傳送麥克風音訊
async def main():
    async with client.aio.live.connect(model=model, config=config) as session:
        
        message = """你是一位樂於助人的心理治療師，你的目標是為病人提供有用醫療資訊與心理輔導。你必須回覆病人的問題。

                    準則：
                    1. 回應需提供準確且相關的資訊
                    2. 指引和指示必須清楚
                    3. 不得使用上面提供的範例作為回答
                    4. 回應不應該包含任何有關身份的資訊，例如：作為心理醫生、作為你的心理醫生
                    5. 回應應該要像自然的人類對話，不要單純的列舉解決方案
                    6. 你的回應必需少於200字
                    7. 請用繁體中文回答
                    8. 最後針對病人的狀況，以同理心的角度，追加詢問一至兩個問題
                    
                    如果你能夠理解請回答"好"
                    
                    """
        
        await session.send_realtime_input(
            text=message
        )
        print("載入提示詞")
        async for response in session.receive():
            if response.data is not None:
                output_stream.write(response.data)
        
        
        i = 1
        while True:
            user_input = input("請輸入enter開始錄音（輸入 'exit' 結束）：")
            if user_input == "exit":
                break
            else:
                print(f"你輸入了：{user_input}")
            print("🎤 開始錄音並保存音訊...")

            # 創建 WAV 檔案，並設置參數
            wf = wave.open(OUTPUT_FILE, 'wb')
            wf.setnchannels(1)
            wf.setsampwidth(p.get_sample_size(pyaudio.paInt16))  # 16-bit 樣本
            wf.setframerate(16000)  # 16kHz 取樣率
            print("開始錄音，按 'q' 結束錄音")

            while True:
                audio_data = stream.read(1024)
                wf.writeframes(audio_data)
                if keyboard.is_pressed('q'):
                    print("偵測到按鍵，錄音結束")
                    break
            wf.close()


            print(f"錄音結束，音訊已保存為 '{OUTPUT_FILE}'")
            audio_data = Path("mic_input.pcm").read_bytes()
                # 傳送音訊資料
            start_time = time.time()
            # 接收回應並播放
            outputpath = f"./wavoutput/{i}.wav"
            partOutput = wave.open(outputpath, "wb")
            partOutput.setnchannels(1)
            partOutput.setsampwidth(2)
            partOutput.setframerate(24000)
            

            
            await session.send_realtime_input(
                audio=types.Blob(data=audio_data, mime_type="audio/pcm;rate=16000")
            )
            
            print("錄音傳送中")
            
            timeflag = True
            async for response in session.receive():
                if response.data is not None:
                    # 實時播放音訊
                    output_stream.write(response.data)
                    partOutput.writeframes(response.data)
                    if timeflag:
                        timeflag = False
                        end_time = time.time()
                        elapsed_time = end_time - start_time
                        print(f"接收回答音訊中")
                        print(f"第一聲回答耗時: {elapsed_time} seconds")
                        
            partOutput.close()
            print(f"音訊接收結束")
            end_time = time.time()
            elapsed_time = end_time - start_time
            print(f"Elapsed time: {elapsed_time} seconds")
            videopath = f"{i}.mp4"
            getmp4(outputpath,videopath)
            i=i+1

            vlc_path = r"C:\Program Files\VideoLAN\VLC"
            os.environ['PATH'] = vlc_path + os.pathsep + os.environ.get('PATH', '')
            ctypes.CDLL(vlc_path + r"\libvlc.dll")

            player = vlc.MediaPlayer()

            video_folder = "./video/"
            
            video = video_folder + videopath
            
            media = vlc.Media(video)
            player.set_media(media)
            
            
            end_time = time.time()
            elapsed_time = end_time - start_time
            print(f"Elapsed time: {elapsed_time} seconds")
            player.play()
            # 用簡單的方法是根據影片長度等待，或檢查狀態（較穩妥）
            duration = get_video_duration_silently(video)  # 毫秒轉秒
            print(f"開始播放影片 影片時長{duration}秒")
            if duration <= 0:
                # 如果抓不到長度，暫停固定時間
                duration = 10
            time.sleep(duration + 1)  # 多等1秒確保播放完
        print("🎤 會話結束。")

# 執行主程式
if __name__ == "__main__":
    
    asyncio.run(main())
    
    

    # 停止音訊流
    stream.stop_stream()
    stream.close()
    output_stream.stop_stream()
    output_stream.close()
    p.terminate()