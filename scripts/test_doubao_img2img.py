import os
import json
import base64
import requests
import argparse
from config import Config

def encode_image(image_path):
    ext = os.path.splitext(image_path)[1].lower().strip('.')
    if ext == "jpg": ext = "jpeg"
    with open(image_path, "rb") as image_file:
        b64 = base64.b64encode(image_file.read()).decode('utf-8')
        return f"data:image/{ext};base64,{b64}"

def test_image_reconstruction(image_path, prompt, output_file="reconstructed_city.jpg", strength=0.7, model_type="4.5"):
    print(f"[INFO] Starting Doubao Image-to-Image Reconstruction (Seedream {model_type})...")

    # Select model based on type
    if model_type == "5.0":
        model_id = Config.IMAGE_MODEL_50
    else:
        model_id = Config.IMAGE_MODEL_45

    url = Config.IMAGE_URL
    api_key = Config.ARK_API_KEY
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    
    # Base64 encode the input image
    print(f"[FILE] Encoding image: {image_path}")
    base64_image = encode_image(image_path)
    
    payload = {
        "model": model_id,
        "prompt": prompt,
        "image": base64_image, # This activates Image-to-Image
        "strength": strength,  # How much to deviate from original (0.0 to 1.0)
        "n": 1,
        "size": "2048x2048",   # Seedream requires high resolution
        "response_format": "b64_json"
    }

    try:
        print(f"[API] Sending request to model: {model_id}")
        print(f"[PROMPT] {prompt}")
        print(f"[STRENGTH] {strength}")
        
        response = requests.post(url, headers=headers, json=payload, timeout=90)
        
        if response.status_code == 200:
            res_data = response.json()
            img_b64 = res_data['data'][0]['b64_json']
            
            with open(output_file, "wb") as f:
                f.write(base64.b64decode(img_b64))
                
            print(f"[SUCCESS] Reconstructed image saved to: {output_file}")
            
        else:
            print(f"[ERROR] API Rejected: {response.status_code} - {response.text}")
            
    except Exception as e:
        print(f"[EXCEPTION] Error: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Doubao Image-to-Image Reconstruction")
    parser.add_argument("--image", required=True, help="Path to the real city scene image")
    parser.add_argument("--prompt", required=True, help="Historical narrative for reconstruction")
    parser.add_argument("--output", default="reconstructed_city.jpg", help="Output filename")
    parser.add_argument("--strength", type=float, default=0.7, help="Reconstruction strength (0.0 to 1.0)")
    parser.add_argument("--model", choices=["4.5", "5.0"], default="4.5", help="Seedream model version")
    
    args = parser.parse_args()
    
    if not os.path.exists(args.image):
        print(f"[ERROR] Input image not found: {args.image}")
    else:
        test_image_reconstruction(args.image, args.prompt, args.output, args.strength, args.model)
