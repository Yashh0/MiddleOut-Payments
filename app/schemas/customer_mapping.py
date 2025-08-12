from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class CustomerMappingBase(BaseModel):
    customer_id: str
    payment_provider: str


class CustomerMappingCreate(CustomerMappingBase):
    pass


class CustomerMappingResponse(CustomerMappingBase):
    id: int
    provider_customer_id: str
    created_at: datetime

    class Config:
        from_attributes = True
