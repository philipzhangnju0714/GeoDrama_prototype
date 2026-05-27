from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List, Optional
import uvicorn
import os
import sys

# Ensure we can import the existing logic
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from text_and_speech import SpatioTemporalNarrativeSystem

app = FastAPI()

# Initialize the system
# Note: Ensure API keys are available in environment or hardcoded in text_and_speech.py
system = SpatioTemporalNarrativeSystem()

class GenerateRequest(BaseModel):
    locations: List[str]
    user_input: Optional[str] = ""

@app.post("/api/generate")
async def generate_narrative(request: GenerateRequest):
    try:
        # Generate narrative and speech
        # This calls the existing tested logic from text_and_speech.py
        result = system.generate_and_convert(
            locations=request.locations,
            user_input=request.user_input,
            output_file=f"narrative_{os.urandom(4).hex()}.mp3" # Unique filename to avoid collisions
        )
        
        if "error" in result:
             raise HTTPException(status_code=500, detail=result["error"])
             
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Mount the current directory as static files to serve css/js/images if any
# We also serve the index.html at the root

app.mount("/static", StaticFiles(directory="."), name="static")

@app.get("/")
async def read_index():
    return FileResponse("index.html")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
