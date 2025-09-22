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


async def main():
    async with client.aio.live.connect(model=model, config=config) as session:
        
        message = "在台灣的桃園最好的大學是哪一間，請用中文回答"
        await session.send_client_content(
            
            turns={"role": "user", "parts": [{"text": message}]}, turn_complete=True
        )
        
        
        timeflag = True
        async for response in session.receive():
            
            if response.data is not None:
                # 實時播放音訊
                stream.write(response.data)
                if timeflag:
                    timeflag = False
                    end_time = time.time()
                    elapsed_time = end_time - start_time
                    print(f"first soundStream time: {elapsed_time} seconds")
        
        
        audio_bytes = Path("output.pcm").read_bytes()
        
        wf = wave.open("response.wav", "wb")
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(24000)


        await session.send_realtime_input(
            audio=types.Blob(data=audio_bytes, mime_type="audio/pcm;rate=16000")
        )
        
        # if stream gets paused, send:
        # await session.send_realtime_input(audio_stream_end=True)
        timeflag = True
        async for response in session.receive():
            
            if response.data is not None:
                # 寫入檔案
                wf.writeframes(response.data)

                # 實時播放音訊
                stream.write(response.data)
                if timeflag:
                    timeflag = False
                    end_time = time.time()
                    elapsed_time = end_time - start_time
                    print(f"first soundStream time: {elapsed_time} seconds")
                
        print("✅ 回應已儲存為 'response.wav'")
        
        wf.close()
        
        audio_bytes2 = Path("output3.pcm").read_bytes()
        
        wf = wave.open("response2.wav", "wb")
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(24000)


        await session.send_realtime_input(
            audio=types.Blob(data=audio_bytes2, mime_type="audio/pcm;rate=16000")
        )
        
        # if stream gets paused, send:
        # await session.send_realtime_input(audio_stream_end=True)
        timeflag = True
        async for response in session.receive():
            
            if response.data is not None:
                # 寫入檔案
                wf.writeframes(response.data)

                # 實時播放音訊
                stream.write(response.data)
                if timeflag:
                    timeflag = False
                    end_time = time.time()
                    elapsed_time = end_time - start_time
                    print(f"first soundStream time: {elapsed_time} seconds")
                
        print("✅ 回應已儲存為 'response2.wav'")
        
        wf.close()

if __name__ == "__main__":
    start_time = time.time()
      
    asyncio.run(main())
    end_time = time.time()
    elapsed_time = end_time - start_time
    print(f"Elapsed time: {elapsed_time} seconds")