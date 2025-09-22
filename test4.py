import asyncio
import wave
import base64
from google import genai
from google.genai.types import LiveConnectConfig, SpeechConfig, VoiceConfig, PrebuiltVoiceConfig,LiveClientContent
from google.generativeai.types import (
    BidiGenerateContentRealtimeInput,
    BidiGenerateContentRealtimeOutput
)

# 設定 API 金鑰與模型名稱
API_KEY = ""
MODEL_NAME = "gemini-2.0-flash-live-001"  # 模型名稱

# 初始化 GenAI 客戶端
client = genai.Client(api_key=API_KEY)

# 音訊設定
SAMPLE_RATE_IN = 16000  # 必須為 16kHz
SAMPLE_RATE_OUT = 24000  # 生成的語音為 24kHz
CHANNELS = 1
SAMPLE_WIDTH = 2
CHUNK_SIZE = 1024

# 語音檔案路徑（16kHz, 16-bit, mono PCM WAV）
AUDIO_INPUT_PATH = "input_audio.wav"  # 請更換為你的音訊檔案路徑

# 設定語音模型
voice_name = "Puck"  # 可選擇其他聲音，如 "Charon", "Fenrir" 等
config = LiveConnectConfig(
    response_modalities=["AUDIO"],
    speech_config=SpeechConfig(
        voice_config=VoiceConfig(
            prebuilt_voice_config=PrebuiltVoiceConfig(
                voice_name=voice_name
            )
        )
    )
)

# 這部分會運行主要的異步流程
async def main():
    try:
        # 開啟語音檔案
        with wave.open(AUDIO_INPUT_PATH, 'rb') as wf:
            if wf.getframerate() != SAMPLE_RATE_IN or wf.getnchannels() != CHANNELS or wf.getsampwidth() != SAMPLE_WIDTH:
                print("音訊檔案格式不正確，請檢查是否為 16kHz、16-bit、mono PCM 格式")
                return
            
            print("音訊檔案格式正確，開始連線並傳送音訊...")

            # 建立 WebSocket 連線
            async with client.aio.live.connect(model=MODEL_NAME, config=config) as session:
                print("🎤 正在傳送語音檔案，請稍候...")

                # 使用 BidiGenerateContentRealtimeInput 創建實時交互內容
                realtime_input = BidiGenerateContentRealtimeInput(
                    content="介紹你自己",  # 可選：可以傳送初始文本訊息
                    input_mode="AUDIO",  # 指定為音訊模式
                )

                # 傳送實時輸入
                await session.send_client_content(realtime_input)

                # 讀取音訊檔案並傳送給 Gemini
                while True:
                    audio_chunk = wf.readframes(CHUNK_SIZE)
                    if not audio_chunk:
                        print("音訊檔案傳送完畢，停止傳送音訊資料")
                        break  # 當音訊檔案讀取完畢，跳出循環
                    
                    print(f"傳送音訊資料塊，大小：{len(audio_chunk)} bytes")

                    # 轉換音訊為 base64 編碼
                    encoded_audio = base64.b64encode(audio_chunk).decode('utf-8')

                    # 創建 BidiGenerateContentRealtimeInput 並傳送音訊資料
                    realtime_input = BidiGenerateContentRealtimeInput(
                        content=encoded_audio,
                        input_mode="AUDIO",
                    )

                    # 傳送音訊資料
                    await session.send_client_content(realtime_input)

                # 接收回應並播放語音
                async for response in session.receive():
                    if isinstance(response, BidiGenerateContentRealtimeOutput):
                        # 儲存回應語音（您可以播放或儲存回應語音）
                        with wave.open("response.wav", "wb") as out_wav:
                            out_wav.setnchannels(1)
                            out_wav.setsampwidth(2)
                            out_wav.setframerate(SAMPLE_RATE_OUT)
                            out_wav.writeframes(response.data)
                        print("✅ 回應已儲存為 'response.wav'")

    except Exception as e:
        print(f"發生錯誤: {e}")

# 執行主程式
asyncio.run(main())
