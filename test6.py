import asyncio
import wave
import base64
import json
from google import genai

from google.genai.types import LiveConnectConfig, SpeechConfig, Part, Blob

# 設定 API 金鑰與模型名稱
API_KEY = ""
MODEL_NAME = "gemini-2.0-flash-live-001"  # 根據需要選擇模型

# 初始化 GenAI 客戶端
client = genai.Client(api_key=API_KEY)

# 設定語音回應配置
voice_name = "Puck"  # 選擇預製語音（例如：Puck、Charon、Fenrir 等）
config = LiveConnectConfig(
    response_modalities=["AUDIO"],
    speech_config=SpeechConfig(
        language_code="cmn-CN"  # 配置語音識別語言
    )
)

# 音訊檔案路徑（16kHz, 16-bit, mono PCM WAV）
AUDIO_INPUT_PATH = "converted.wav"  # 更換為你的音訊檔案路徑

# 這部分會運行主要的異步流程
async def main():
   
        # 開啟語音檔案
        with open(AUDIO_INPUT_PATH, 'rb') as f:
            audio_bytes = f.read()

            # 將音訊資料轉換為 Base64 編碼
            encoded_audio = base64.b64encode(audio_bytes).decode('utf-8')

             # 創建 Part 物件，直接使用 Base64 編碼的音訊資料
            audio_part = Part(
                inlineData={"mimeType": "audio/wav","data": encoded_audio}
            )

            # 建立 WebSocket 連線
            async with client.aio.live.connect(model=MODEL_NAME, config=config) as session:
                print("🎤 正在傳送音訊檔案，請稍候...")
                out_f = wave.open("response.wav", "wb")
                out_f.setnchannels(1)
                out_f.setsampwidth(2)
                out_f.setframerate(24000)
                # 傳送音訊資料並請求模型回應
                response = await session.send_realtime_input(
                        audio=Blob(data=audio_bytes, mime_type="audio/pcm;rate=16000")
                    )

                # 處理回應
                async for response in session.receive():
                    if response.data is not None:
                        out_f.writeframes(response.data)
                
                print("✅ 回應已儲存為 'response_audio.wav'")
                out_f.close()
        f.close()

 

# 執行主程式
asyncio.run(main())
