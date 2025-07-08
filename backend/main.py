import torch
from fastapi import FastAPI, Form, Request
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pathlib import Path
import time
import io
import sys

# Add the backend directory to the Python path
sys.path.append(str(Path(__file__).resolve().parent))

from generate_image import ImageGenerator

# --- Absolute Path Setup ---
# This makes the app runnable from any directory
BACKEND_DIR = Path(__file__).resolve().parent
ROOT_DIR = BACKEND_DIR.parent
FRONTEND_DIR = ROOT_DIR / "frontend"

# --- Application Setup ---
app = FastAPI()

# --- CORS Middleware ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Model Loading and Static Files ---
generator = None

generated_images_dir = BACKEND_DIR / "generated_images"
generated_images_dir.mkdir(exist_ok=True)
app.mount("/images", StaticFiles(directory=generated_images_dir), name="images")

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

@app.post("/generate")
def generate_image_api(req: GenerationRequest, http_request: Request):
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
    
    timestamp = time.strftime("%Y%m%d-%H%M%S")
    output_filename = f"generated_image_{timestamp}.png"
    output_path = generated_images_dir / output_filename
    image.save(output_path)
    
    print(f"Image saved to {output_path}")
    
    image_url = f"/images/{output_filename}"
    full_image_url = f"{http_request.base_url.scheme}://{http_request.base_url.netloc}{image_url}"

    return {"image_url": image_url, "full_image_url": full_image_url}

@app.on_event("shutdown")
def cleanup():
    global generator
    del generator
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    print("Resources cleaned up.")

# Mount the frontend directory as the last step
app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend") 