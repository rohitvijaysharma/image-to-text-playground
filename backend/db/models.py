from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from .database import Base
from datetime import datetime

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=True) # Nullable for OAuth-only users
    is_active = Column(Boolean, default=True)
    credits = Column(Integer, default=100) # New users get 100 credits

    prompts = relationship("Prompt", back_populates="user")

class Prompt(Base):
    __tablename__ = "prompts"

    id = Column(Integer, primary_key=True, index=True)
    prompt_text = Column(String, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    user_id = Column(Integer, ForeignKey("users.id"))

    user = relationship("User", back_populates="prompts")
    images = relationship("GeneratedImage", back_populates="prompt")

class GeneratedImage(Base):
    __tablename__ = "generated_images"

    id = Column(Integer, primary_key=True, index=True)
    image_path = Column(String, unique=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    prompt_id = Column(Integer, ForeignKey("prompts.id"))

    prompt = relationship("Prompt", back_populates="images")
