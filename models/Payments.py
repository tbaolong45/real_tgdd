from sqlalchemy import Column, Numeric, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime
from pydantic import BaseModel, ConfigDict

class Payment(Base):
    __tablename__ = "payments"

    payment_id = Column(Integer, primary_key=True, index=True)
    status = Column(String(100))
    amount = Column(Numeric)
    payment_method = Column(String(100))
    paid_at = Column(DateTime, nullable=True)
    order_id = Column(Integer, ForeignKey("orders.order_id"))

    order = relationship("Order", back_populates="pay", foreign_keys="[Payment.order_id]")

class PaymentBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    status: str
    payment_method: str
    amount: float
    paid_at: datetime | None
    order_id: int

class PaymentCreate(BaseModel):
    pass

class PaymentRead(PaymentBase):
    payment_id: int

class PaymentRemove(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    payment_id: int

class PaymentUpdate(PaymentBase):
    status: str
    payment_method: str
    amount: float
    paid_at: datetime | None
    order_id: int