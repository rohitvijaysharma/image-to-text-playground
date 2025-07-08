import torch
from fastapi import FastAPI, Form
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pathlib import Path
import time
import io

# Adjust the import path to find generate_image
from generate_image import ImageGenerator

# --- Application Setup ---
app = FastAPI()

# --- CORS Middleware ---
# This allows the frontend (running on a different origin) to communicate with the backend.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

# Create a directory for generated images
static_dir = Path("generated_images")
static_dir.mkdir(exist_ok=True)
app.mount("/images", StaticFiles(directory=static_dir), name="images")

# --- Model Loading ---
# Load the model once when the server starts
generator = None

@app.on_event("startup")
def load_model():
    global generator
    print("Loading and compiling model...")
    generator = ImageGenerator()
    print("Model ready.")

# --- API Endpoints ---
class GenerationRequest(BaseModel):
    prompt: str
    negative_prompt: str = "blurry, low quality, bad anatomy, deformed, ugly, disfigured, poor lighting"
    num_inference_steps: int = 30
    guidance_scale: float = 7.5
    height: int = 1024
    width: int = 1024

@app.get("/")
def read_root():
    # Serve the frontend HTML file
    frontend_path = Path("../frontend/index.html")
    if frontend_path.exists():
        return HTMLResponse(content=frontend_path.read_text(), status_code=200)
    return {"error": "Frontend not found"}, 404

@app.post("/generate")
def generate_image_api(req: GenerationRequest):
    if generator is None:
        return {"error": "Model is not loaded yet"}, 503

    image = generator.generate(
        prompt=req.prompt,
        negative_prompt=req.negative_prompt,
        num_inference_steps=req.num_inference_steps,
        guidance_scale=req.guidance_scale,
        height=req.height,
        width=req.width,
    )
    
    # --- Save Image ---
    timestamp = time.strftime("%Y%m%d-%H%M%S")
    output_filename = f"generated_image_{timestamp}.png"
    output_path = static_dir / output_filename
    image.save(output_path)
    
    print(f"Image saved to {output_path}")
    
    # Return the path to the image
    return {"image_url": f"/images/{output_filename}"}

@app.on_event("shutdown")
def cleanup():
    global generator
    del generator
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    print("Resources cleaned up.") 