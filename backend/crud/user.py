from sqlalchemy.orm import Session
from backend.db import models
from backend.schemas import user as user_schema
from backend.core.security import get_password_hash

def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def create_user(db: Session, user: user_schema.UserCreate):
    hashed_password = get_password_hash(user.password)
    db_user = models.User(email=user.email, hashed_password=hashed_password, credits=1000)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def get_user_credits(db: Session, user_id: int):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    return user.credits if user else 0

def deduct_credits(db: Session, user_id: int, amount: int):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if user and user.credits >= amount:
        user.credits -= amount
        db.commit()
        db.refresh(user)
        return True
    return False
