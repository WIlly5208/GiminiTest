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
import threading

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
                    若能理解請說"瞭解"兩個字
                    """
        
        await session.send_realtime_input(
            text=message
        )
        print("sendText1")
        async for response in session.receive():
            if response.data is not None:
                output_stream.write(response.data)
        
        
        
        while True:
            user_input = input("請輸入文字（輸入 'exit' 結束）：")
            if user_input == "exit":
                print("結束迴圈")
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


            print(f"錄音結束，音訊已保存為 '{OUTPUT_FILE}'")


            audio_data = Path("mic_input.pcm").read_bytes()
                # 傳送音訊資料
            await session.send_realtime_input(
                audio=types.Blob(data=audio_data, mime_type="audio/pcm;rate=16000")
            )
            print("pass1")
            # 接收回應並播放
            i = 1
            buffer = bytearray()
            seconds_per_file = 5
            sample_rate = 24000
            channels = 1
            sampwidth = 2
            bytes_per_second = sample_rate * channels * sampwidth
            chunk_size = bytes_per_second * seconds_per_file
            async for response in session.receive():
                print("pass2")
                if response.data is not None:
                    buffer.extend(response.data)

                    if len(buffer) >= chunk_size:
                        outputpath = f"./wavoutput/{i}.wav"
                        with wave.open(outputpath, "wb") as partOutput:
                            partOutput.setnchannels(channels)
                            partOutput.setsampwidth(sampwidth)
                            partOutput.setframerate(sample_rate)
                            partOutput.writeframes(buffer[:chunk_size])

                        # 去掉已寫入的部分
                        buffer = buffer[chunk_size:]

                        videopath = f"{i}.mp4"
                        threading.Thread(target=getmp4, args=(outputpath, videopath)).start()

                        i += 1
                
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