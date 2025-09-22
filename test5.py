import asyncio
import wave
from google import genai
from google.genai.types import LiveConnectConfig, SpeechConfig, VoiceConfig, PrebuiltVoiceConfig,LiveClientContent,LiveClientRealtimeInput, Part
from pathlib import Path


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
        language_code="cmn-CN"
    )
)

# 音訊檔案路徑（16kHz, 16-bit, mono PCM WAV）
AUDIO_INPUT_PATH = "converted.wav"  # 更換為你的音訊檔案路徑

# 這部分會運行主要的異步流程
async def main():
   
        # 開啟語音檔案
       
            

            # 建立 WebSocket 連線
            async with client.aio.live.connect(model=MODEL_NAME, config=config) as session:
                print("🎤 正在傳送音訊檔案，請稍候...")
                audio_bytes = Path("output.pcm").read_bytes()
        
                wf = wave.open("response.wav", "wb")
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(24000)

                # 傳送音訊資料並請求模型回應
                response = await session.send_client_content(
                    turns={
                        "role": "user",
                        "parts": [{"text": audio_bytes}]  # 傳送音訊檔案
                    },
                    turn_complete=True  # 設置為 True，表示該回合結束
                )

                # 處理回應
                async for response in session.receive():
                    if response.data is not None:
                        wf.writeframes(response.data)
                print("✅ 回應已儲存為 'response.wav'")
        
                wf.close()



# 執行主程式
asyncio.run(main())
