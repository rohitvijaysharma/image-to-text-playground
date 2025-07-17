from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from backend.core.security import get_current_user, get_db
from backend.schemas import user as user_schema, image as image_schema
from backend.crud import user as user_crud, history as history_crud
from backend.core.model_loader import get_generator, get_model_status, ModelStatus
from pydantic import BaseModel, Field
from typing import List
from fastapi.responses import JSONResponse, StreamingResponse
import io
import uuid
import os
import json
import asyncio

router = APIRouter()

class ImagePrompt(BaseModel):
    prompt: str
    negative_prompt: str = "blurry, low quality, bad anatomy, deformed, ugly, disfigured, poor lighting"
    num_inference_steps: int = 30
    guidance_scale: float = 7.5
    height: int = 1024
    width: int = 1024
    num_images_per_prompt: int = Field(default=1, ge=1, le=5)

@router.post("/generate", response_model=image_schema.Prompt)
async def generate_image(
    prompt_req: ImagePrompt,
    current_user: user_schema.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if get_model_status() != ModelStatus.READY:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Model is not ready, please try again shortly.",
        )
        
    cost_per_image = 1
    total_cost = cost_per_image * prompt_req.num_images_per_prompt

    if not user_crud.deduct_credits(db, user_id=current_user.id, amount=total_cost):
        raise HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail=f"Insufficient credits. This action costs {total_cost} credits, but you only have {current_user.credits}.",
        )

    generator = get_generator()
    if not generator:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Model is marked as loaded, but could not be retrieved.",
        )

    images = generator.generate(
        prompt=prompt_req.prompt,
        negative_prompt=prompt_req.negative_prompt,
        num_inference_steps=prompt_req.num_inference_steps,
        guidance_scale=prompt_req.guidance_scale,
        height=prompt_req.height,
        width=prompt_req.width,
        num_images_per_prompt=prompt_req.num_images_per_prompt,
    )

    if not images:
        raise HTTPException(status_code=500, detail="Image generation failed.")
    
    db_prompt = history_crud.create_prompt(db, prompt=image_schema.PromptCreate(prompt_text=prompt_req.prompt), user_id=current_user.id)

    # Ensure the user-specific directory exists
    user_image_dir = f"generated_images/{current_user.id}"
    os.makedirs(user_image_dir, exist_ok=True)

    for image in images:
        filename = f"{uuid.uuid4()}.png"
        image_path = os.path.join(user_image_dir, filename)
        image.save(image_path)
        
        # Store relative path for the database
        db_path = f"{current_user.id}/{filename}"
        history_crud.create_generated_image(db, image=image_schema.GeneratedImageCreate(image_path=db_path), prompt_id=db_prompt.id)

    db.refresh(db_prompt)
    return db_prompt

@router.post("/generate-stream")
async def generate_image_stream(
    prompt_req: ImagePrompt,
    current_user: user_schema.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if get_model_status() != ModelStatus.READY:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Model is not ready, please try again shortly.",
        )
        
    cost_per_image = 1
    total_cost = cost_per_image * prompt_req.num_images_per_prompt

    if not user_crud.deduct_credits(db, user_id=current_user.id, amount=total_cost):
        raise HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail=f"Insufficient credits. This action costs {total_cost} credits, but you only have {current_user.credits}.",
        )

    generator = get_generator()
    if not generator:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Model is marked as loaded, but could not be retrieved.",
        )

    # Ensure the user-specific directory exists
    user_image_dir = f"generated_images/{current_user.id}"
    os.makedirs(user_image_dir, exist_ok=True)

    generated_images = []
    progress_queue = asyncio.Queue()

    async def generate_and_stream():
        try:
            print(f"Starting generation for prompt: {prompt_req.prompt}")
            
            # Use the same approach as the working non-streaming endpoint
            images = generator.generate(
                prompt=prompt_req.prompt,
                negative_prompt=prompt_req.negative_prompt,
                num_inference_steps=prompt_req.num_inference_steps,
                guidance_scale=prompt_req.guidance_scale,
                height=prompt_req.height,
                width=prompt_req.width,
                num_images_per_prompt=prompt_req.num_images_per_prompt,
            )
            print(f"Generation completed, got {len(images) if images else 0} images")

            # Create a new database session for the streaming operations
            from backend.db.database import SessionLocal
            db_stream = SessionLocal()
            try:
                # Create database prompt entry
                db_prompt = history_crud.create_prompt(db_stream, prompt=image_schema.PromptCreate(prompt_text=prompt_req.prompt), user_id=current_user.id)
                
                # Process generated images
                for i, image in enumerate(images):
                    filename = f"{uuid.uuid4()}.png"
                    image_path = os.path.join(user_image_dir, filename)
                    image.save(image_path)
                    
                    # Store relative path for the database
                    db_path = f"{current_user.id}/{filename}"
                    history_crud.create_generated_image(db_stream, image=image_schema.GeneratedImageCreate(image_path=db_path), prompt_id=db_prompt.id)
                    
                    generated_images.append(db_path)
                    
                    # Send image completion event
                    yield f"data: {json.dumps({'type': 'image_complete', 'image_path': db_path, 'index': i, 'total': len(images)})}\n\n"

                # Send completion event
                yield f"data: {json.dumps({'type': 'complete', 'images': generated_images})}\n\n"
                
            finally:
                db_stream.close()
            
        except Exception as e:
            import traceback
            print(f"Generation error: {e}")
            print(f"Traceback: {traceback.format_exc()}")
            yield f"data: {json.dumps({'type': 'error', 'message': str(e)})}\n\n"

    return StreamingResponse(
        generate_and_stream(),
        media_type="text/plain",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "Content-Type": "text/event-stream",
        }
    )

@router.get("/history", response_model=List[image_schema.Prompt])
async def get_history(
    skip: int = 0,
    limit: int = 10,
    current_user: user_schema.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return history_crud.get_user_history(db, user_id=current_user.id, skip=skip, limit=limit)

@router.get("/cost")
async def get_cost_per_image():
    return {"cost_per_image": 1}

@router.get("/model-status")
async def get_model_status_endpoint():
    status = get_model_status()
    return {
        "status": status.value if hasattr(status, 'value') else str(status),
        "ready": status == ModelStatus.READY,
        "message": "Model is ready for generation" if status == ModelStatus.READY else "Model is not ready"
    }
