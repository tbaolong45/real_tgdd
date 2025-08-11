from sqlalchemy import Column, Numeric, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from database import Base
from pydantic import BaseModel, ConfigDict

class Order(Base):
    __tablename__ = "orders"

    order_id = Column(Integer, primary_key=True, index=True)
    order_date = Column(String(100))
    status = Column(String(100))
    total_amount = Column(Numeric)
    shipping_address = Column(String(500))
    user_id = Column(Integer, ForeignKey("users.user_id"))
    
    buyer = relationship("User", back_populates="order", foreign_keys="[Order.user_id]")
    item = relationship("OrderItem", back_populates="order1", foreign_keys="[OrderItem.order_id]")
    pay = relationship("Payment", back_populates="order", foreign_keys="[Payment.order_id]")

class OrderBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    order_date: str
    status: str
    total_amount: float
    shipping_address: str
    user_id: int

class OrderCreate(BaseModel):
    pass

class OrderRead(OrderBase):
    order_id: int

class OrderRemove(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    order_id: int

class OrderUpdate(OrderBase):
    order_date: str
    status: str
    total_amount: float
    shipping_address: str
    user_id: int