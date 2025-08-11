from typing import Optional
from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import relationship
from database import Base
from pydantic import BaseModel, EmailStr, ConfigDict
from datetime import datetime

class User(Base):
    __tablename__ = "users"

    user_id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100))
    email = Column(String(500), unique=True)
    password_hash = Column(String(500))
    phone_number = Column(String(20))
    address = Column(String(500))
    role = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)
    
    order = relationship("Order", back_populates="buyer", foreign_keys="[Order.user_id]")
    rv = relationship("Review", back_populates="cmt", foreign_keys="[Review.user_id]")

class UserBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    email: EmailStr
    password_hash: str 
    phone_number: str | None
    address: str
    role: str 
    created_at: datetime | None
    updated_at: datetime | None

class UserCreate(BaseModel):
    pass

class UserRead(UserBase):
    user_id: int

class UserRemove(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    user_id: int

class UserUpdate(UserBase):
    email: EmailStr
    password_hash: str 
    phone_number: str | None
    address: str
    role: str 
    created_at: datetime | None
    updated_at: datetime | None