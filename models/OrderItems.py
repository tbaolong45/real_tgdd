from sqlalchemy import Column, Numeric, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from database import Base
from pydantic import BaseModel, ConfigDict

class OrderItem(Base):
    __tablename__ = "order_items"

    order_item_id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.product_id"))
    quantity = Column(Integer)
    unit_price = Column(Numeric)
    order_id = Column(Integer, ForeignKey("orders.order_id"))

    order1 = relationship("Order", back_populates="item", foreign_keys="[OrderItem.order_id]")
    product = relationship("Product", back_populates="item1", foreign_keys="[OrderItem.product_id]")

class OrderItemBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    product_id: int
    quantity: int
    unit_price: float
    order_id: int

class OrderItemCreate(BaseModel):
    pass

class OrderItemRead(OrderItemBase):
    order_item_id: int

class OrderItemRemove(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    order_item_id: int

class OrderItemUpdate(OrderItemBase):
    product_id: int
    quantity: int
    unit_price: float
    order_id: int