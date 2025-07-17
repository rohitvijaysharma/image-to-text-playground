#!/usr/bin/env python3
"""
Test script to verify streaming image generation functionality
"""
import asyncio
import json
import time
from backend.services.image_generator import ImageGenerator

def test_progress_callback():
    """Test the progress callback functionality"""
    print("Testing progress callback...")
    
    def progress_callback(step, total_steps, num_images):
        progress = (step / total_steps) * 100
        print(f"Progress: {progress:.1f}% (Step {step}/{total_steps})")
    
    # Initialize generator
    generator = ImageGenerator()
    
    # Test with a simple prompt and fewer steps for faster testing
    print("Generating test image...")
    images = generator.generate(
        prompt="A simple red circle",
        num_inference_steps=10,  # Fewer steps for testing
        num_images_per_prompt=1,
        progress_callback=progress_callback
    )
    
    print(f"Generated {len(images)} image(s)")
    return len(images) > 0

if __name__ == "__main__":
    try:
        success = test_progress_callback()
        if success:
            print("✅ Progress callback test passed!")
        else:
            print("❌ Progress callback test failed!")
    except Exception as e:
        print(f"❌ Test failed with error: {e}") 