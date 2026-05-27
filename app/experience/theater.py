# app/experience/theater.py
import requests
import uuid
import base64
import json
from config import Config

class AudioTheater:
    """
    表征空间 (Representational Space): 声音剧场。
    将文字转化为感官体验。
    """
    def __init__(self):
        self.app_id = Config.SPEECH_APP_ID
        self.token = Config.SPEECH_ACCESS_TOKEN
        self.url = Config.SPEECH_URL

    def text_to_speech(self, text, output_file="narrative.mp3"):
        headers = {
            "Content-Type": "application/json",
            "X-Api-App-Id": self.app_id,
            "X-Api-Access-Key": self.token,
            "X-Api-Resource-Id": Config.SPEECH_RESOURCE_ID,
            "X-Api-Request-Id": str(uuid.uuid4())
        }
        
        data = {
            "user": {"uid": str(uuid.uuid4())},
            "req_params": {
                "text": text,
                "voice_type": Config.SPEECH_INSTANCE_ID,
                "speaker": Config.SPEECH_SPEAKER_ID,
                "model": Config.SPEECH_MODEL_TYPE,
                "audio_params": {
                    "format": "mp3",
                    "sample_rate": Config.SPEECH_SAMPLE_RATE,
                    "speech_rate": Config.SPEECH_SPEED,
                    "loudness_rate": Config.SPEECH_LOUDNESS,
                    "bit_rate": Config.SPEECH_BIT_RATE,
                    "emotion": Config.SPEECH_EMOTION,
                    "emotion_scale": Config.SPEECH_EMOTION_SCALE
                },
                "additions": json.dumps({
                    "context_texts": [Config.SPEECH_INSTRUCTION],
                    "silence_duration": Config.SPEECH_SILENCE_DURATION,
                    "post_process": {
                        "pitch": Config.SPEECH_PITCH
                    }
                })
            }
        }
        
        response = requests.post(self.url, headers=headers, json=data, stream=True)
        if response.status_code == 200:
            full_audio_base64 = ""
            try:
                for line in response.iter_lines():
                    if not line:
                        continue
                    chunk = json.loads(line.decode('utf-8'))
                    
                    # Log if there's an error in the chunk header
                    if chunk.get("header") and chunk["header"].get("code") != 0:
                        continue
                    
                    audio_segment = chunk.get("data")
                    if audio_segment:
                        full_audio_base64 += audio_segment
                
                if full_audio_base64:
                    audio_data = base64.b64decode(full_audio_base64)
                    with open(output_file, "wb") as f:
                        f.write(audio_data)
                    return output_file, full_audio_base64
            except Exception as e:
                raise Exception(f"Stream Parsing Error: {str(e)}")
        
        # If we reach here, either status_code != 200 or parsing failed to produce audio
        err_msg = ""
        try:
            if response.status_code != 200:
                err_msg = response.text
            else:
                err_msg = "Stream finished but no audio data found."
        except:
            err_msg = "Response body already consumed."
            
        raise Exception(f"TTS Failed: {response.status_code} - {err_msg}")
