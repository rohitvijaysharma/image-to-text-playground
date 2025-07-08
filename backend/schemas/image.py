from pydantic import BaseModel
from datetime import datetime
from typing import List

class GeneratedImageBase(BaseModel):
    image_path: str

class GeneratedImageCreate(GeneratedImageBase):
    pass

class GeneratedImage(GeneratedImageBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

class PromptBase(BaseModel):
    prompt_text: str

class PromptCreate(PromptBase):
    pass

class Prompt(PromptBase):
    id: int
    created_at: datetime
    images: List[GeneratedImage] = []

    class Config:
        from_attributes = True
