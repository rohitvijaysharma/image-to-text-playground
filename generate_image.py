import torch
from diffusers import DiffusionPipeline

# --- Configuration ---
# Set to 'cuda' to use your H100 GPU
device = "cuda"
# Recommended for H100 for speed and memory efficiency
# Use torch.float16 or torch.bfloat16 depending on your model's preference and H100's capability
# H100 fully supports bfloat16, which is often more stable than float16 for training/inference
dtype = torch.bfloat16 # or torch.float16

# Model ID for Stable Diffusion XL Base 1.0
model_id = "stabilityai/stable-diffusion-xl-base-1.0"

# Your prompt
prompt = "A majestic space station orbiting a vibrant blue and green planet, highly detailed, photorealistic, 8k, cinematic lighting"
negative_prompt = "blurry, low quality, bad anatomy, deformed, ugly, disfigured, poor lighting"

# --- Load the Pipeline ---
print(f"Loading Stable Diffusion XL model: {model_id}...")
# Make sure to specify torch_dtype and variant="fp16" or "bf16" for optimized weights
# If you encounter issues with bf16 variant, try "fp16"
pipe = DiffusionPipeline.from_pretrained(
    model_id,
    torch_dtype=dtype,
    use_safetensors=True,
    variant="fp16" # Use "fp16" variant for SDXL base, it's generally optimized for this.
                  # If you download a custom checkpoint that is bf16, then specify variant="bf16"
)
pipe.to(device)

# --- Optimize for H100 (FlashAttention, compile) ---
# FlashAttention is automatically used by xformers if available and compatible.
# You can explicitly enable it if needed, but diffusers often handles it.
# pipe.enable_xformers_memory_efficient_attention() # Uncomment if you face memory issues or want to ensure it's on

# torch.compile for further optimization (PyTorch 2.0+ feature)
# This compiles the model graph for faster execution.
# It can take a bit longer for the first run, but subsequent runs are faster.
print("Compiling model with torch.compile (first run might be slower)...")
pipe.unet = torch.compile(pipe.unet, mode="reduce-overhead", fullgraph=True)
pipe.vae = torch.compile(pipe.vae, mode="reduce-overhead", fullgraph=True)
# Note: Compiling the text encoder is usually not necessary as it's less compute-intensive.

# --- Generate Image ---
print(f"Generating image for prompt: '{prompt}'")
with torch.no_grad(): # Inference should be done without gradient tracking
    image = pipe(
        prompt=prompt,
        negative_prompt=negative_prompt,
        num_inference_steps=30, # Number of steps for generation (e.g., 20-50)
        guidance_scale=7.5,    # How strongly the image aligns to the prompt
        height=1024,           # SDXL native resolution
        width=1024,            # SDXL native resolution
    ).images[0]

# --- Save Image ---
output_filename = "generated_image_sdxl.png"
image.save(output_filename)
print(f"Image saved to {output_filename}")

# --- Clean up (optional) ---
# To free up GPU memory if you're done
del pipe
if torch.cuda.is_available():
    torch.cuda.empty_cache()

