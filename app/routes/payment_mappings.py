from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.db import get_db
from app.services.payment_mapping_service import PaymentMappingService
from app.schemas.payment_mapping import (
    PaymentMappingCreate, 
    PaymentMappingUpdate, 
    PaymentMappingResponse, 
    PaymentMappingList
)
from app.schemas.customer_mapping import CustomerMappingCreate, CustomerMappingResponse

router = APIRouter(prefix="/payment-mappings", tags=["payment-mappings"])


@router.get("/", response_model=PaymentMappingList)
def get_payment_mappings(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Number of records to return"),
    customer_id: Optional[int] = Query(None, description="Filter by customer ID"),
    payment_provider: Optional[str] = Query(None, description="Filter by payment provider"),
    mapping_type: Optional[str] = Query(None, description="Filter by mapping type"),
    status: Optional[str] = Query(None, description="Filter by status"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    db: Session = Depends(get_db)
):
    """Get all payment mappings with pagination and filtering"""
    service = PaymentMappingService(db)
    mappings = service.get_payment_mappings(
        skip=skip,
        limit=limit,
        customer_id=customer_id,
        payment_provider=payment_provider,
        mapping_type=mapping_type,
        status=status,
        is_active=is_active
    )
    total = service.get_payment_mappings_count(
        customer_id=customer_id,
        payment_provider=payment_provider,
        mapping_type=mapping_type,
        status=status,
        is_active=is_active
    )
    
    return PaymentMappingList(
        payment_mappings=mappings,
        total=total,
        page=skip // limit + 1,
        size=len(mappings)
    )


@router.get("/{mapping_id}", response_model=PaymentMappingResponse)
def get_payment_mapping(mapping_id: int, db: Session = Depends(get_db)):
    """Get payment mapping by ID"""
    service = PaymentMappingService(db)
    mapping = service.get_payment_mapping_by_id(mapping_id)
    
    if not mapping:
        raise HTTPException(status_code=404, detail="Payment mapping not found")
    
    return mapping


@router.post("/", response_model=PaymentMappingResponse, status_code=201)
def create_payment_mapping(mapping_data: PaymentMappingCreate, db: Session = Depends(get_db)):
    """Create a new payment mapping"""
    service = PaymentMappingService(db)
    
    try:
        mapping = service.create_payment_mapping(mapping_data)
        return mapping
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/{mapping_id}", response_model=PaymentMappingResponse)
def update_payment_mapping(
    mapping_id: int, 
    mapping_data: PaymentMappingUpdate, 
    db: Session = Depends(get_db)
):
    """Update payment mapping information"""
    service = PaymentMappingService(db)
    
    try:
        mapping = service.update_payment_mapping(mapping_id, mapping_data)
        if not mapping:
            raise HTTPException(status_code=404, detail="Payment mapping not found")
        return mapping
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{mapping_id}", status_code=204)
def delete_payment_mapping(mapping_id: int, db: Session = Depends(get_db)):
    """Soft delete payment mapping"""
    service = PaymentMappingService(db)
    success = service.delete_payment_mapping(mapping_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="Payment mapping not found")


@router.delete("/{mapping_id}/hard", status_code=204)
def hard_delete_payment_mapping(mapping_id: int, db: Session = Depends(get_db)):
    """Hard delete payment mapping from database"""
    service = PaymentMappingService(db)
    success = service.hard_delete_payment_mapping(mapping_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="Payment mapping not found")


@router.get("/internal/{internal_payment_id}", response_model=PaymentMappingResponse)
def get_payment_mapping_by_internal_id(internal_payment_id: str, db: Session = Depends(get_db)):
    """Get payment mapping by internal payment ID"""
    service = PaymentMappingService(db)
    mapping = service.get_payment_mapping_by_internal_id(internal_payment_id)
    
    if not mapping:
        raise HTTPException(status_code=404, detail="Payment mapping not found")
    
    return mapping


@router.get("/external/{external_payment_id}/{payment_provider}", response_model=PaymentMappingResponse)
def get_payment_mapping_by_external_id(
    external_payment_id: str, 
    payment_provider: str, 
    db: Session = Depends(get_db)
):
    """Get payment mapping by external payment ID and provider"""
    service = PaymentMappingService(db)
    mapping = service.get_payment_mapping_by_external_id(external_payment_id, payment_provider)
    
    if not mapping:
        raise HTTPException(status_code=404, detail="Payment mapping not found")
    
    return mapping


@router.get("/customer/{customer_id}", response_model=List[PaymentMappingResponse])
def get_payment_mappings_by_customer(
    customer_id: int,
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Number of records to return"),
    db: Session = Depends(get_db)
):
    """Get all payment mappings for a specific customer"""
    service = PaymentMappingService(db)
    mappings = service.get_mappings_by_customer(customer_id, skip=skip, limit=limit)
    
    return mappings


# Customer Mapping routes
@router.post("/mappings", response_model=CustomerMappingResponse, status_code=201)
def create_customer_mapping(
    mapping_data: CustomerMappingCreate,
    db: Session = Depends(get_db)
):
    """Create a new customer mapping with payment provider"""
    service = PaymentMappingService(db)
    
    try:
        # This will automatically call fetch_from_provider and save to DB
        mapping = service.create_mapping(mapping_data)
        return mapping
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create mapping: {str(e)}")


@router.get("/mappings/{customer_id}", response_model=CustomerMappingResponse)
def get_customer_mapping(customer_id: str, db: Session = Depends(get_db)):
    """Get customer mapping by customer ID"""
    service = PaymentMappingService(db)
    mapping = service.get_mapping_by_customer(customer_id)
    
    if not mapping:
        raise HTTPException(status_code=404, detail="Customer mapping not found")
    
    return mapping


@router.get("/mappings/{customer_id}/{payment_provider}", response_model=CustomerMappingResponse)
def get_customer_mapping_by_provider(
    customer_id: str, 
    payment_provider: str, 
    db: Session = Depends(get_db)
):
    """Get customer mapping by customer ID and payment provider"""
    service = PaymentMappingService(db)
    mapping = service.get_mapping_by_customer_and_provider(customer_id, payment_provider)
    
    if not mapping:
        raise HTTPException(
            status_code=404, 
            detail=f"Customer mapping not found for customer {customer_id} with provider {payment_provider}"
        )
    
    return mapping
