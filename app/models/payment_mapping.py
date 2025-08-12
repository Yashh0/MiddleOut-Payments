from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db import Base


class PaymentMapping(Base):
    __tablename__ = "payment_mappings"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    payment_provider = Column(String, nullable=False)  # e.g., "stripe", "paypal", "square"
    external_payment_id = Column(String, nullable=False)
    internal_payment_id = Column(String, unique=True, index=True, nullable=False)
    mapping_type = Column(String, nullable=False)  # e.g., "subscription", "one_time", "refund"
    status = Column(String, default="active")  # e.g., "active", "inactive", "deleted"
    mapping_metadata = Column(Text, nullable=True)  # JSON string for additional data
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationship with Customer
    customer = relationship("Customer", back_populates="payment_mappings")

    def __repr__(self):
        return f"<PaymentMapping(id={self.id}, customer_id={self.customer_id}, payment_provider='{self.payment_provider}')>"
