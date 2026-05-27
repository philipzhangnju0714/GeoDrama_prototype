# app/perception/scene_perceiver.py
import requests
import time
from config import Config

class ScenePerceiver:
    """
    [PERCEPTION] 2. 通过视觉模型理解用户周边的视觉氛围。
    """
    def __init__(self):
        self.api_key = Config.ARK_API_KEY
        self.url = "https://ark.cn-beijing.volces.com/api/v3/chat/completions"
        self.model = "doubao-seed-2-0-lite-260215"

    def describe_scene(self, image_base64: str) -> str:
        """根据 Base64 图片获取简短的场景与氛围描述"""
        if not image_base64:
            return "识别失败"

        start_v = time.time()
        print(f"👁️ [2. SCENE PERCEIVER] 🚀 模型启动：正在上传图片至豆包视觉模型...")
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }

        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text", 
                            "text": "告诉我 图片的场景是什么，直接 告诉我 以及氛围是什么 ，直接告诉我 言简意赅"
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{image_base64}",
                                "detail": "low"  # 开启低延迟模式
                            }
                        }
                    ]
                }
            ],
            "max_tokens": 50,
            "thinking": {"type": "disabled"}, # 强制关闭深度思考以提速
            "stream": False
        }

        try:
            # 🚀 最终校准：25秒超时应对 150KB 图片上传+识别，完美平衡
            response = requests.post(self.url, headers=headers, json=payload, timeout=25)
            duration = (time.time() - start_v) * 1000
            
            if response.status_code == 200:
                result = response.json()
                description = result['choices'][0]['message']['content'].strip()
                print(f"👁️ [2. SCENE PERCEIVER] ✅ 识别完成 | 耗时: {duration:.2f}ms | 画面感应: [{description}]")
                return description
            else:
                print(f"❌ [2. SCENE PERCEIVER] 请求失败 ({response.status_code}): {response.text}")
                return "识别失败"
        except Exception as e:
            print(f"❌ [2. SCENE PERCEIVER EXCEPTION] {e}")
            return "暂无视觉输入"
