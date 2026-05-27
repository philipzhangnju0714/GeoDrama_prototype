import os
import json
import base64
import requests
from config import Config

def test_image_generation():
    print("[INFO] Starting Doubao Image Generation (Seedream) API Test...")

    # Use centralized config from config.py
    url = Config.IMAGE_URL
    api_key = Config.ARK_API_KEY
    model_id = Config.IMAGE_MODEL
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    
    prompt_text = "一个充满数字人文气息的赛博朋克风历史古迹，结合中国传统建筑和霓虹灯光，高清，电影级质感"
    
    payload = {
        "model": model_id,
        "prompt": prompt_text,
        "n": 1,
        "size": "2048x2048", # Seedream 5.0 requires high resolution (at least 3.6M pixels)
        "response_format": "b64_json"
    }

    try:
        print(f"[API] Sending request to model: {model_id}")
        print(f"[PROMPT] {prompt_text}")
        
        response = requests.post(url, headers=headers, json=payload, timeout=60)
        
        if response.status_code == 200:
            res_data = response.json()
            img_b64 = res_data['data'][0]['b64_json']
            
            output_file = "test_doubao_output.jpg"
            with open(output_file, "wb") as f:
                f.write(base64.b64decode(img_b64))
                
            print(f"[SUCCESS] Image saved to: {output_file}")
            print("To use 'Image-to-Image', add an 'image' field with base64 data to the API payload.")
            
        else:
            print(f"[ERROR] API Rejected: {response.status_code} - {response.text}")
            
    except Exception as e:
        print(f"[EXCEPTION] HTTP Error: {e}")

if __name__ == "__main__":
    test_image_generation()
