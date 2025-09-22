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
import requests
import threading

import queue


audio_queue = queue.Queue()
write_queue = queue.Queue()

def write_worker():
    i = 0
    while True:
        buffer = write_queue.get()
        if buffer is None:
            break  # 結束訊號
        outputpath = f"./wavoutput/{i}.wav"
        videopath = f"{i}.mp4"
        with wave.open(outputpath, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(24000)
            wf.writeframes(buffer)
        # call getmp4 asynchronously or here
        getmp4(outputpath, videopath)
        i += 1

client = genai.Client(api_key="")
model = "gemini-2.0-flash-live-001"

config = types.LiveConnectConfig(
    response_modalities=["AUDIO"],
    speech_config=types.SpeechConfig(
        language_code="cmn-CN",
    )
)
# 音訊播放配置
p = pyaudio.PyAudio()
stream = p.open(
    format=pyaudio.paInt16,  # 16-bit audio
    channels=1,  # 單聲道
    rate=24000,  # 設定播放的取樣率
    output=True
)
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

async def main():
    async with client.aio.live.connect(model=model, config=config) as session:
        audio_bytes = Path("output.pcm").read_bytes()
        
        wf = wave.open("response.wav", "wb")
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(24000)


        await session.send_realtime_input(
            audio=types.Blob(data=audio_bytes, mime_type="audio/pcm;rate=16000")
        )
        # 啟動寫檔執行緒
        threading.Thread(target=write_worker).start()

        buffer = bytearray()
        chunk_size = 24000 * 2 * 2
        # if stream gets paused, send:
        # await session.send_realtime_input(audio_stream_end=True)
        timeflag = True
        async for response in session.receive():
            
            if response.data is not None:
                # 寫入檔案
                
                audio_data = response.data
                # 立刻送給播放設備，確保連續播放
                stream.write(audio_data)

                # 同時累積音訊，5秒一塊放進寫檔 queue
                buffer.extend(audio_data)
                if len(buffer) >= chunk_size:
                    write_queue.put(buffer[:chunk_size])
                    buffer = buffer[chunk_size:]
                    
    

                if timeflag:
                    timeflag = False
                    end_time = time.time()
                    elapsed_time = end_time - start_time
                    print(f"first soundStream time: {elapsed_time} seconds")
                    
        write_queue.put(buffer[:chunk_size])
        buffer = buffer[chunk_size:]
          
           

                
        print("✅ 回應已儲存為 'response.wav'")
        
        wf.close()

if __name__ == "__main__":
    start_time = time.time()
      
    asyncio.run(main())
    end_time = time.time()
    elapsed_time = end_time - start_time
    print(f"Elapsed time: {elapsed_time} seconds")