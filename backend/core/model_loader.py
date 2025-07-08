from backend.services.image_generator import ImageGenerator
from typing import TYPE_CHECKING, Optional
from enum import Enum

class ModelStatus(str, Enum):
    NOT_LOADED = "not_loaded"
    LOADING = "loading"
    READY = "ready"

if TYPE_CHECKING:
    from backend.services.image_generator import ImageGenerator

generator: Optional["ImageGenerator"] = None
model_status: ModelStatus = ModelStatus.NOT_LOADED

def load_model() -> "ImageGenerator":
    global generator, model_status
    if generator is None:
        print("Initializing ImageGenerator...")
        model_status = ModelStatus.LOADING
        generator = ImageGenerator()
        model_status = ModelStatus.READY
        print("ImageGenerator Initialized.")
    return generator

def get_generator() -> Optional["ImageGenerator"]:
    return generator

def get_model_status() -> ModelStatus:
    return model_status
