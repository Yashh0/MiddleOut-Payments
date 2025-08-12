from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db import Base


class CustomerMapping(Base):
    __tablename__ = "customer_mappings"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(String, nullable=False, index=True)  # From client's system
    payment_provider = Column(String, nullable=False)  # 'stripe', 'razorpay', 'paypal'
    provider_customer_id = Column(String, nullable=False)  # From payment provider
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    def __repr__(self):
        return f"<CustomerMapping(id={self.id}, customer_id='{self.customer_id}', payment_provider='{self.payment_provider}')>"
