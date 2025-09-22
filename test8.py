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

# 捕捉並傳送麥克風音訊
async def main():
    async with client.aio.live.connect(model=model, config=config) as session:
        print("🎤 開始錄音並保存音訊...")

        # 創建 WAV 檔案，並設置參數
        wf = wave.open(OUTPUT_FILE, 'wb')
        wf.setnchannels(1)
        wf.setsampwidth(p.get_sample_size(pyaudio.paInt16))  # 16-bit 樣本
        wf.setframerate(16000)  # 16kHz 取樣率

        # 錄製音訊並保存到檔案
        for _ in range(0, int(16000 / 1024 * 5)):
            audio_data = stream.read(1024)
            wf.writeframes(audio_data)  # 保存錄音數據到檔案

        print(f"錄音結束，音訊已保存為 '{OUTPUT_FILE}'")
        
        
        audio_data = Path("mic_input.pcm").read_bytes()
            # 傳送音訊資料
        await session.send_realtime_input(
            audio=types.Blob(data=audio_data, mime_type="audio/pcm;rate=16000")
        )
        print("pass1")
        # 接收回應並播放
        
        async for response in session.receive():
            print("pass2")
            if response.data is not None:
                
                # 實時播放音訊
                output_stream.write(response.data)
        print("🎤 會話結束。")

# 執行主程式
if __name__ == "__main__":
    start_time = time.time()
    asyncio.run(main())
    end_time = time.time()
    elapsed_time = end_time - start_time
    print(f"Elapsed time: {elapsed_time} seconds")

    # 停止音訊流
    stream.stop_stream()
    stream.close()
    output_stream.stop_stream()
    output_stream.close()
    p.terminate()