import base64
import requests
import asyncio
from config import Config

class ImageReconstructor:
    """
    [EXPERIENCE] 视觉重构器：负责将实时画面与历史叙事片段合成为重构意象。
    """
    def __init__(self):
        self.url = Config.IMAGE_URL
        self.api_key = Config.ARK_API_KEY
        self.model = Config.IMAGE_MODEL # Default to 4.5 or 5.0 as per config

    async def reconstruct(self, image_base64: str, historical_context: str):
        """
        调用 Seedream 模型进行 Img2Img 重构
        """
        if not image_base64.startswith("data:"):
            image_base64 = f"data:image/jpeg;base64,{image_base64}"

        # 构造绘图提示词
        prompt = f"Historical scene reconstruction based on: {historical_context}. Realistic, cinematic lighting, maintaining the same perspective and layout."

        payload = {
            "model": self.model,
            "prompt": prompt,
            "image": image_base64,
            "strength": 0.7,
            "size": "2048x2048",
            "response_format": "b64_json"
        }
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        try:
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None, lambda: requests.post(self.url, headers=headers, json=payload, timeout=60)
            )
            
            if response.status_code == 200:
                res_data = response.json()
                return res_data['data'][0]['b64_json']
            else:
                print(f"[RECONSTRUCTOR] API Error: {response.status_code} - {response.text}")
                return None
        except Exception as e:
            print(f"[RECONSTRUCTOR] Exception: {e}")
            return None
