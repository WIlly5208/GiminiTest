import asyncio
import wave
from google import genai
from google.genai.types import LiveConnectConfig, SpeechConfig, VoiceConfig, PrebuiltVoiceConfig,LiveClientContent,LiveClientRealtimeInput
import base64

# 設定 API 金鑰與模型名稱
API_KEY = ""
MODEL_NAME = "gemini-2.0-flash-live-001"

# 初始化 GenAI 客戶端

client = genai.Client(api_key=API_KEY)

# 音訊設定
SAMPLE_RATE_IN = 16000  # 必須為 16kHz
SAMPLE_RATE_OUT = 24000  # 生成的語音為 24kHz
CHANNELS = 1
SAMPLE_WIDTH = 2
CHUNK_SIZE = 1024

# 語音檔案路徑（16kHz, 16-bit, mono PCM WAV）
AUDIO_INPUT_PATH = "converted.wav"  # 更換為實際檔案路徑

# 設定語音模型
voice_name = "Puck"  # 可選擇其他聲音，如 "Charon", "Fenrir" 等
config = LiveConnectConfig(
    response_modalities=["AUDIO"],
    speech_config=SpeechConfig(
        language_code="cmn-CN"
    )
)


# 這部分會運行主要的異步流程
async def main():
    try:
        with wave.open(AUDIO_INPUT_PATH, 'rb') as w:
            if w.getframerate() != SAMPLE_RATE_IN or w.getnchannels() != CHANNELS or w.getsampwidth() != SAMPLE_WIDTH:
                print("音訊檔案格式不正確，請檢查是否為 16kHz、16-bit、mono PCM 格式")
                return
            # 建立 WebSocket 連線
            async with client.aio.live.connect(model=MODEL_NAME, config=config) as session:
                print("🎤 連線成功，正在傳送語音訊息...")
                wf = wave.open("response.wav", "wb")
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(24000)

                # 傳送文字訊息
                await session.send_client_content(turns={"role": "user", "parts": [{"text": "介紹一下你自己"}]}, turn_complete=True)
                
                while True:
                    audio_chunk = w.readframes(CHUNK_SIZE)
                    if not audio_chunk:
                        print("音訊檔案傳送完畢，停止傳送音訊資料")
                        break  # 當音訊檔案讀取完畢，跳出循環
                    
                    print(f"傳送音訊資料塊，大小：{len(audio_chunk)} bytes")
                    
                    # 將音訊資料轉換為 base64 編碼
                    encoded_audio = base64.b64encode(audio_chunk).decode('utf-8')
                    
                      # 創建 LiveClientContent 對象，傳遞 base64 編碼的音訊
                    live_content = LiveClientRealtimeInput(
                        audio = encoded_audio
                    )

                    # 發送音訊資料給 Gemini
                    await session.send_realtime_input(live_content)

                    

                # 等待並接收模型回應
                async for response in session.receive():
                    if response.data is not None:
                        wf.writeframes(response.data)
                wf.close()

    except Exception as e:
        print(f"發生錯誤: {e}")


asyncio.run(main())