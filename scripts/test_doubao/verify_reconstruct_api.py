import requests
import base64
import os
import json

def test_api_reconstruct():
    url = "http://127.0.0.1:8000/api/reconstruct"
    headers = {
        "X-Session-ID": "test-session-123",
        "Content-Type": "application/json"
    }
    
    # Use the previously generated sample image
    img_path = r"C:\Users\schc5\.gemini\antigravity\brain\544aaac3-7c66-4c72-8249-b22f0ea181c7\modern_city_sample_jpg_1774254923864.png"
    
    if not os.path.exists(img_path):
        print(f"Error: Sample image not found at {img_path}")
        return

    with open(img_path, "rb") as f:
        img_b64 = base64.b64encode(f.read()).decode('utf-8')

    # 1. Start session first to initialize aggregator
    requests.post("http://127.0.0.1:8000/api/engine/start", 
                  headers=headers, 
                  json={"locations": ["Nanjing Market"], "lang": "zh"})

    payload = {
        "image_base64": img_b64,
        "session_id": "test-session-123"
    }

    print("Sending reconstruction request...")
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=90)
        if response.status_code == 200:
            data = response.json()
            if data['status'] == 'success':
                print("SUCCESS: Reconstruction received.")
                with open("verification_reconstruction_api.jpg", "wb") as f:
                    f.write(base64.b64decode(data['image']))
                print("Result saved to verification_reconstruction_api.jpg")
            else:
                print(f"FAILED: {data['message']}")
        else:
            print(f"ERROR: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"EXCEPTION: {e}")

if __name__ == "__main__":
    test_api_reconstruct()
