import torch
from diffusers import DiffusionPipeline
from pathlib import Path
import time
from typing import Callable, Optional

class ImageGenerator:
    def __init__(self):
        # --- Configuration ---
        self.device = "cuda"
        self.dtype = torch.bfloat16
        self.model_id = "stabilityai/stable-diffusion-xl-base-1.0"

        # --- Load and Compile Pipeline ---
        print(f"Loading Stable Diffusion XL model: {self.model_id}...")
        self.pipe = DiffusionPipeline.from_pretrained(
            self.model_id,
            torch_dtype=self.dtype,
            use_safetensors=True,
            variant="fp16"
        )
        self.pipe.to(self.device)

        print("Compiling model with torch.compile...")
        self.pipe.unet = torch.compile(self.pipe.unet, mode="reduce-overhead", fullgraph=True)
        self.pipe.vae = torch.compile(self.pipe.vae, mode="reduce-overhead", fullgraph=True)
        print("Model loaded and compiled.")

    def generate(
        self,
        prompt: str,
        negative_prompt: str = "blurry, low quality, bad anatomy, deformed, ugly, disfigured, poor lighting",
        num_inference_steps: int = 30,
        guidance_scale: float = 7.5,
        height: int = 1024,
        width: int = 1024,
        num_images_per_prompt: int = 1,
        progress_callback: Optional[Callable[[int, int, int], None]] = None,
    ):
        print(f"Generating {num_images_per_prompt} image(s) for prompt: '{prompt}'")
        
        # Custom callback for progress tracking
        def callback_fn(step, timestep, latents):
            if progress_callback:
                progress_callback(step, num_inference_steps, num_images_per_prompt)
        
        with torch.no_grad():
            images = self.pipe(
                prompt=prompt,
                negative_prompt=negative_prompt,
                num_inference_steps=num_inference_steps,
                guidance_scale=guidance_scale,
                height=height,
                width=width,
                num_images_per_prompt=num_images_per_prompt,
                callback=callback_fn,
                callback_steps=1,  # Call every step
            ).images
        return images

