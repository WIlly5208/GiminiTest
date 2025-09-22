import asyncio
import wave
from google import genai
from google.genai import types
import time

client = genai.Client(api_key="")
model = "gemini-2.0-flash-live-001"

config = {"response_modalities": ["AUDIO"]}
config = types.LiveConnectConfig(
    response_modalities=["AUDIO"],
    speech_config=types.SpeechConfig(
        language_code="cmn-CN",
    )
)

async def main():
    async with client.aio.live.connect(model=model, config=config) as session:
        wf = wave.open("response.wav", "wb")
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(24000)

        message = "在台灣的桃園最好的大學是哪一間，請用中文回答"
        await session.send_client_content(
            
            turns={"role": "user", "parts": [{"text": message}]}, turn_complete=True
        )

        async for response in session.receive():
            if response.data is not None:
                wf.writeframes(response.data)
        print("✅ 回應已儲存為 'response.wav'")
        

            # Un-comment this code to print audio data info
            # if response.server_content.model_turn is not None:
            #      print(response.server_content.model_turn.parts[0].inline_data.mime_type)
        
        
        wf.close()

if __name__ == "__main__":
    start_time = time.time()  
    asyncio.run(main())
    end_time = time.time()
    elapsed_time = end_time - start_time
    print(f"Elapsed time: {elapsed_time} seconds")
    
   