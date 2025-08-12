from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class PaymentMappingBase(BaseModel):
    customer_id: int
    payment_provider: str
    external_payment_id: str
    internal_payment_id: str
    mapping_type: str
    status: str = "active"
    mapping_metadata: Optional[str] = None


class PaymentMappingCreate(PaymentMappingBase):
    pass


class PaymentMappingUpdate(BaseModel):
    customer_id: Optional[int] = None
    payment_provider: Optional[str] = None
    external_payment_id: Optional[str] = None
    internal_payment_id: Optional[str] = None
    mapping_type: Optional[str] = None
    status: Optional[str] = None
    mapping_metadata: Optional[str] = None
    is_active: Optional[bool] = None


class PaymentMappingResponse(PaymentMappingBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class PaymentMappingWithCustomer(PaymentMappingResponse):
    customer: Optional[Dict[str, Any]] = None


class PaymentMappingList(BaseModel):
    payment_mappings: List[PaymentMappingResponse]
    total: int
    page: int
    size: int
