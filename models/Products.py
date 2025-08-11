from sqlalchemy import Numeric, Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from database import Base
from pydantic import BaseModel, ConfigDict
from sqlalchemy.types import TypeDecorator
from datetime import datetime
from urllib.parse import urlparse

class URLType(TypeDecorator):
    impl = String(500)  # store as VARCHAR(500)

    def process_bind_param(self, value, dialect):
        if value:
            parsed = urlparse(value)
            if not parsed.scheme or not parsed.netloc:
                raise ValueError(f"Invalid URL: {value}")
        return value

    def process_result_value(self, value, dialect):
        return value  # just return as string

class Product(Base):
    __tablename__ = "products"

    product_id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100))
    description = Column(String(500), nullable = True)
    price = Column(Numeric)
    stock_quantity = Column(Integer)
    image_url = Column(URLType, nullable=True)
    category_id = Column(Integer, ForeignKey("categories.category_id"))
    brand_id = Column(Integer, ForeignKey("brands.brand_id"))
    created_at = Column(DateTime)

    item1 = relationship("OrderItem", back_populates="product", foreign_keys="[OrderItem.product_id]")
    cate = relationship("Category", back_populates="prod", foreign_keys="[Product.category_id]")
    bra = relationship("Brand", back_populates="produ", foreign_keys="[Product.brand_id]")
    ess = relationship("Review",back_populates="ass", foreign_keys="[Review.product_id]")

class ProductBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    name: str
    description: str | None
    price: float
    stock_quantity: int
    image_url: str
    category_id: int
    brand_id: int
    created_at: datetime
class ProductCreate(BaseModel):
    pass

class ProductRead(ProductBase):
    product_id: int

class ProductRemove(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    Product_id: int

class ProductUpdate(ProductBase):
    name: str
    description: str | None
    price: float
    stock_quantity: int
    image_url: str
    category_id: int
    brand_id: int
    created_at: datetime