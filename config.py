import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    # Text Generation (Ark / Doubao)
    ARK_API_KEY = os.getenv('ARK_API_KEY')
    TEXT_BASE_URL = "https://ark.cn-beijing.volces.com/api/v3"
    # TEXT_MODEL = "doubao-seed-1-6-flash-250828" doubao-seed-1-6-251015 doubao-seed-1-8-251228 
    TEXT_MODEL = "doubao-seed-2-0-lite-260215"
    
    # Image Generation (Seedream)
    # 5.0 Lite: Most Intelligent, support real-time web search
    IMAGE_MODEL_50 = "doubao-seedream-5-0-260128"
    # 4.5: Best Visual Aesthetics and Stability
    IMAGE_MODEL_45 = "doubao-seedream-241215" 
    IMAGE_MODEL = IMAGE_MODEL_50 # Temporarily 5.0 for verification, user can switch back to 4.5 later
    
    IMAGE_URL = "https://ark.cn-beijing.volces.com/api/v3/images/generations"

    # --- Speech Synthesis (Volcano Engine / Doubao) ---
    SPEECH_APP_ID = os.getenv('SPEECH_APP_ID')
    SPEECH_ACCESS_TOKEN = os.getenv('SPEECH_ACCESS_TOKEN')
    
    # --- 1. Resource ID (决定模型族 - Header 中使用) ---
    # 根据 V3 文档，这里固定填: "seed-tts-2.0"
    SPEECH_RESOURCE_ID = "seed-tts-2.0"
    
    # --- 2. Instance ID (模型实例 ID - Body 的 voice_type 中使用，决定扣费) ---
    # - 推荐 (增购包版): "TTS-SeedTTS2.02000000584440895234"
    # - 试用版: "TTS-SeedTTS2.02000000581905102146"
    SPEECH_INSTANCE_ID = "TTS-SeedTTS2.02000000584440895234"

    # --- 3. Speaker ID (音色 ID - Body 的 speaker 中使用，决定谁在说话) ---
    # - Vivi 2.0: "zh_female_vv_uranus_bigtts"
    # - 小何 2.0: "zh_female_xiaohe_uranus_bigtts"
    # - 云舟 2.0: "zh_male_m191_uranus_bigtts"
    # - 小天 2.0: "zh_male_taocheng_uranus_bigtts"
    SPEECH_SPEAKER_ID = "zh_female_vv_uranus_bigtts" 
    
    # --- 3. Expressiveness & Parameters (表现力与自定义参数) ---
    # [Seed-TTS 2.0 专用] 语气指令: 使用专业指挥语，挖掘音色的深度
    SPEECH_INSTRUCTION = "有质感的人文气息的叙述朗读方式，便于听者感知其中的城市历史。"
    
    # [旧版标签] 情感标签: "storytelling" (说书), "radio" (电台), "natural" (自然),ASMR
    SPEECH_EMOTION = "radio" 
    # - 情感强度: 1.0 - 5.0 (默认 4.0，5.0 最显著)
    SPEECH_EMOTION_SCALE = 5
    # - 语速: -50 (0.5x) 到 100 (2.0x)
    SPEECH_SPEED = 0
    # - 音量: -50 (0.5x) 到 100 (2.0x)
    SPEECH_LOUDNESS = 0
    # [NEW] 音调: -12 到 12 (负值更沉稳，正值更清亮)
    SPEECH_PITCH = -2
    
    # --- 4. Advanced Specs (高级规格) ---
    # - 模型版本 (V3 核心开关): "seed-tts-2.0-expressive","seed-tts-2.0-standard"
    SPEECH_MODEL_TYPE = "seed-tts-2.0-expressive"
    # - 句尾静音 (ms): 0 - 30000
    SPEECH_SILENCE_DURATION = 100
    # - 采样率 & 编码
    SPEECH_SAMPLE_RATE = 24000
    # - 比特率 (只对MP3有效): 64000, 128000 等
    SPEECH_BIT_RATE = 128000

    # API Endpoint & Cluster
    SPEECH_URL = "https://openspeech.bytedance.com/api/v3/tts/unidirectional"
    SPEECH_CLUSTER = "volcano_tts" 

    # AMap Config
    AMAP_KEY = os.getenv('AMAP_KEY')
    AMAP_SECURITY_JS_CODE = os.getenv('AMAP_SECURITY_JS_CODE')

    # Project Paths
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    STATIC_DIR = os.path.join(BASE_DIR, "static")
    
    # Server Config
    HOST = "0.0.0.0"
    PORT = 8000
