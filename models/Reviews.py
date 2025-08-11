from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from database import Base
from pydantic import BaseModel, ConfigDict
from datetime import datetime

class Review(Base):
    __tablename__ = "reviews"

    review_id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.user_id"))
    product_id = Column(Integer, ForeignKey("products.product_id"))
    rating = Column(Integer)
    comment = Column(String(1000))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    cmt = relationship("User", back_populates="rv", foreign_keys="[Review.user_id]")
    ass = relationship("Product", back_populates="ess", foreign_keys="[Review.product_id]")

class ReviewBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user_id: int
    product_id: int
    rating: int
    comment: str
    created_at: datetime | None

class ReviewCreate(BaseModel):
    pass

class ReviewRead(ReviewBase):
    review_id: int

class ReviewRemove(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    review_id: int

class ReviewUpdate(ReviewBase):
    user_id: int
    product_id: int
    rating: int
    comment: str
    created_at: datetime | None