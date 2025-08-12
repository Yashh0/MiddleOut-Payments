from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.db import get_db
from app.services.customer_service import CustomerService
from app.schemas.customer import CustomerCreate, CustomerUpdate, CustomerResponse, CustomerList

router = APIRouter(prefix="/customers", tags=["customers"])


@router.get("/", response_model=CustomerList)
def get_customers(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Number of records to return"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    db: Session = Depends(get_db)
):
    """Get all customers with pagination and filtering"""
    service = CustomerService(db)
    customers = service.get_customers(skip=skip, limit=limit, is_active=is_active)
    total = service.get_customers_count(is_active=is_active)
    
    return CustomerList(
        customers=customers,
        total=total,
        page=skip // limit + 1,
        size=len(customers)
    )


@router.get("/{customer_id}", response_model=CustomerResponse)
def get_customer(customer_id: int, db: Session = Depends(get_db)):
    """Get customer by ID"""
    service = CustomerService(db)
    customer = service.get_customer_by_id(customer_id)
    
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    return customer


@router.post("/", response_model=CustomerResponse, status_code=201)
def create_customer(customer_data: CustomerCreate, db: Session = Depends(get_db)):
    """Create a new customer"""
    service = CustomerService(db)
    
    try:
        customer = service.create_customer(customer_data)
        return customer
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/{customer_id}", response_model=CustomerResponse)
def update_customer(
    customer_id: int, 
    customer_data: CustomerUpdate, 
    db: Session = Depends(get_db)
):
    """Update customer information"""
    service = CustomerService(db)
    
    try:
        customer = service.update_customer(customer_id, customer_data)
        if not customer:
            raise HTTPException(status_code=404, detail="Customer not found")
        return customer
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{customer_id}", status_code=204)
def delete_customer(customer_id: int, db: Session = Depends(get_db)):
    """Soft delete customer"""
    service = CustomerService(db)
    success = service.delete_customer(customer_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="Customer not found")


@router.delete("/{customer_id}/hard", status_code=204)
def hard_delete_customer(customer_id: int, db: Session = Depends(get_db)):
    """Hard delete customer from database"""
    service = CustomerService(db)
    success = service.hard_delete_customer(customer_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="Customer not found")


@router.get("/external/{external_id}", response_model=CustomerResponse)
def get_customer_by_external_id(external_id: str, db: Session = Depends(get_db)):
    """Get customer by external ID"""
    service = CustomerService(db)
    customer = service.get_customer_by_external_id(external_id)
    
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    return customer


@router.get("/email/{email}", response_model=CustomerResponse)
def get_customer_by_email(email: str, db: Session = Depends(get_db)):
    """Get customer by email"""
    service = CustomerService(db)
    customer = service.get_customer_by_email(email)
    
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    return customer
