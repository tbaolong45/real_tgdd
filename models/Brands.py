from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from database import Base
from pydantic import BaseModel, ConfigDict

class Brand(Base):
    __tablename__ = "brands"

    brand_id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100))

    produ = relationship("Product", back_populates="bra", foreign_keys="[Product.brand_id]")

class BrandBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    name: str
class BrandCreate(BaseModel):
    pass

class BrandRead(BrandBase):
    brand_id: int

class BrandRemove(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    brand_id: int

class BrandUpdate(BrandBase):
    name: str