from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import List, Optional
from app.models.customer import Customer
from app.schemas.customer import CustomerCreate, CustomerUpdate


class CustomerService:
    def __init__(self, db: Session):
        self.db = db

    def get_customers(
        self, 
        skip: int = 0, 
        limit: int = 100, 
        is_active: Optional[bool] = None
    ) -> List[Customer]:
        """Get customers with optional filtering and pagination"""
        query = self.db.query(Customer)
        
        if is_active is not None:
            query = query.filter(Customer.is_active == is_active)
        
        return query.offset(skip).limit(limit).all()

    def get_customer_by_id(self, customer_id: int) -> Optional[Customer]:
        """Get customer by ID"""
        return self.db.query(Customer).filter(Customer.id == customer_id).first()

    def get_customer_by_external_id(self, external_id: str) -> Optional[Customer]:
        """Get customer by external ID"""
        return self.db.query(Customer).filter(Customer.external_id == external_id).first()

    def get_customer_by_email(self, email: str) -> Optional[Customer]:
        """Get customer by email"""
        return self.db.query(Customer).filter(Customer.email == email).first()

    def create_customer(self, customer_data: CustomerCreate) -> Customer:
        """Create a new customer"""
        # Check if customer with same external_id or email already exists
        existing_customer = self.db.query(Customer).filter(
            and_(
                Customer.external_id == customer_data.external_id,
                Customer.email == customer_data.email
            )
        ).first()
        
        if existing_customer:
            raise ValueError("Customer with this external_id or email already exists")

        db_customer = Customer(**customer_data.model_dump())
        self.db.add(db_customer)
        self.db.commit()
        self.db.refresh(db_customer)
        return db_customer

    def update_customer(self, customer_id: int, customer_data: CustomerUpdate) -> Optional[Customer]:
        """Update customer information"""
        db_customer = self.get_customer_by_id(customer_id)
        if not db_customer:
            return None

        update_data = customer_data.model_dump(exclude_unset=True)
        
        # Check for unique constraints if updating email or external_id
        if "email" in update_data:
            existing_email = self.get_customer_by_email(update_data["email"])
            if existing_email and existing_email.id != customer_id:
                raise ValueError("Email already exists")

        if "external_id" in update_data:
            existing_external_id = self.get_customer_by_external_id(update_data["external_id"])
            if existing_external_id and existing_external_id.id != customer_id:
                raise ValueError("External ID already exists")

        for field, value in update_data.items():
            setattr(db_customer, field, value)

        self.db.commit()
        self.db.refresh(db_customer)
        return db_customer

    def delete_customer(self, customer_id: int) -> bool:
        """Soft delete customer by setting is_active to False"""
        db_customer = self.get_customer_by_id(customer_id)
        if not db_customer:
            return False

        db_customer.is_active = False
        self.db.commit()
        return True

    def hard_delete_customer(self, customer_id: int) -> bool:
        """Hard delete customer from database"""
        db_customer = self.get_customer_by_id(customer_id)
        if not db_customer:
            return False

        self.db.delete(db_customer)
        self.db.commit()
        return True

    def get_customers_count(self, is_active: Optional[bool] = None) -> int:
        """Get total count of customers"""
        query = self.db.query(Customer)
        
        if is_active is not None:
            query = query.filter(Customer.is_active == is_active)
        
        return query.count()
