# main.py
import uvicorn
import os
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from app.api import app
from config import Config

# Mount static files
os.makedirs("static", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
async def read_index():
    index_path = os.path.join("static", "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"message": "GeoDrama is running."}

@app.get("/en")
async def read_en():
    en_path = os.path.join("static", "en.html")
    if os.path.exists(en_path):
        return FileResponse(en_path)
    # Fallback to index if en.html doesn't exist yet
    return FileResponse(os.path.join("static", "index.html"))

if __name__ == "__main__":
    print(f"Starting GeoDrama 2.0 on {Config.HOST}:{Config.PORT}")
    uvicorn.run(app, host=Config.HOST, port=Config.PORT)
