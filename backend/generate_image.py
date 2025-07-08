import torch
from diffusers import DiffusionPipeline
from pathlib import Path
import time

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
    ):
        print(f"Generating image for prompt: '{prompt}'")
        with torch.no_grad():
            image = self.pipe(
                prompt=prompt,
                negative_prompt=negative_prompt,
                num_inference_steps=num_inference_steps,
                guidance_scale=guidance_scale,
                height=height,
                width=width,
            ).images[0]
        return image

# --- Main block for testing ---
if __name__ == "__main__":
    # Create a directory to save images
    output_dir = Path("generated_images")
    output_dir.mkdir(exist_ok=True)

    print("Initializing ImageGenerator...")
    generator = ImageGenerator()

    # Your prompt
    prompt = "A majestic space station orbiting a vibrant blue and green planet, highly detailed, photorealistic, 8k, cinematic lighting"
    
    image = generator.generate(prompt=prompt)
    
    # --- Save Image ---
    timestamp = time.strftime("%Y%m%d-%H%M%S")
    output_filename = output_dir / f"generated_image_{timestamp}.png"
    image.save(output_filename)
    print(f"Image saved to {output_filename}")

    # --- Clean up (optional, as the object goes out of scope) ---
    del generator
    if torch.cuda.is_available():
        torch.cuda.empty_cache()

