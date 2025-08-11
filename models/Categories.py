from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from database import Base
from pydantic import BaseModel, ConfigDict

class Category(Base):
    __tablename__ = "categories"

    category_id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100))

    prod = relationship("Product", back_populates="cate", foreign_keys="[Product.category_id]")

class CategoryBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    name: str
class CategoryCreate(BaseModel):
    pass

class CategoryRead(CategoryBase):
    category_id: int

class CategoryRemove(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    category_id: int

class CategoryUpdate(CategoryBase):
    name: str