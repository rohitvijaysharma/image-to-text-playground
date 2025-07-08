from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from backend.db import database, models
from backend.api.endpoints import auth, image
from backend.core.model_loader import load_model, get_model_status
import os

# --- Load Model on startup ---
print("Loading model... This may take a few minutes.")
load_model()
print("Model loaded. Server is ready.")
# -----------------------------

models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(
    title="Flux Text-to-Image API",
    description="API for generating images from text prompts using Flux.",
    version="0.1.0",
)

# Mount static files
static_files_path = os.path.join(os.path.dirname(__file__), "../../frontend/static")
app.mount("/static", StaticFiles(directory=static_files_path), name="static")

generated_images_path = os.path.join(os.path.dirname(__file__), "../../generated_images")
app.mount("/generated_images", StaticFiles(directory=generated_images_path), name="generated_images")

app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(image.router, prefix="/api", tags=["Image Generation"])

@app.get("/api/status")
async def get_status():
    return {"status": get_model_status()}

@app.get("/health", tags=["Health"])
async def health_check():
    """
    Health check endpoint to ensure the API is running.
    """
    return {"status": "ok"}

@app.get("/", response_class=FileResponse)
async def read_index():
    template_path = os.path.join(os.path.dirname(__file__), "../../frontend/templates/index.html")
    return FileResponse(template_path)
