from sqlalchemy.orm import Session
from backend.db import models
from backend.schemas import image as image_schema

def create_prompt(db: Session, prompt: image_schema.PromptCreate, user_id: int):
    db_prompt = models.Prompt(**prompt.dict(), user_id=user_id)
    db.add(db_prompt)
    db.commit()
    db.refresh(db_prompt)
    return db_prompt

def create_generated_image(db: Session, image: image_schema.GeneratedImageCreate, prompt_id: int):
    db_image = models.GeneratedImage(**image.dict(), prompt_id=prompt_id)
    db.add(db_image)
    db.commit()
    db.refresh(db_image)
    return db_image

def get_user_history(db: Session, user_id: int, skip: int = 0, limit: int = 10):
    return db.query(models.Prompt).filter(models.Prompt.user_id == user_id).order_by(models.Prompt.created_at.desc()).offset(skip).limit(limit).all()
