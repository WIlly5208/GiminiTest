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
                    若能理解請說"瞭解"兩個字
                    """
        
        await session.send_realtime_input(
            text=message
        )
        print("sendText1")
        timeflag = True
        async for response in session.receive():
            
            if response.data is not None:
                pass

        
        
        
        
        audio_bytes = Path("output_4.pcm").read_bytes()
        
        wf = wave.open("response.wav", "wb")
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(24000)


        await session.send_realtime_input(
            audio=types.Blob(data=audio_bytes, mime_type="audio/pcm;rate=16000")
        )

        end_time = time.time()
        elapsed_time = end_time - start_time
        print(f"sendAudio1(我好難過) time: {elapsed_time} seconds")
        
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
                    print(f"responseAudio1 time: {elapsed_time} seconds")
                
        print("✅ 回應已儲存為 'response.wav'")
        
        wf.close()
        
        audio_bytes2 = Path("output_5.pcm").read_bytes()
        
        wf = wave.open("response2.wav", "wb")
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(24000)


        await session.send_realtime_input(
            audio=types.Blob(data=audio_bytes2, mime_type="audio/pcm;rate=16000")
        )

        
        end_time = time.time()
        elapsed_time = end_time - start_time
        print(f"sendAudio2(最近工作好多壓力好大) time: {elapsed_time} seconds")
        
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
                    print(f"responseAudio2 time: {elapsed_time} seconds")
                
        print("✅ 回應已儲存為 'response2.wav'")
        
        wf.close()

if __name__ == "__main__":
    start_time = time.time()
      
    asyncio.run(main())
    end_time = time.time()
    elapsed_time = end_time - start_time
    print(f"Elapsed time: {elapsed_time} seconds")