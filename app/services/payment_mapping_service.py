from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_
from typing import List, Optional
from app.models.payment_mapping import PaymentMapping
from app.models.customer import Customer
from app.models.customer_mapping import CustomerMapping
from app.schemas.payment_mapping import PaymentMappingCreate, PaymentMappingUpdate
from app.schemas.customer_mapping import CustomerMappingCreate


class PaymentMappingService:
    def __init__(self, db: Session):
        self.db = db

    def get_payment_mappings(
        self,
        skip: int = 0,
        limit: int = 100,
        customer_id: Optional[int] = None,
        payment_provider: Optional[str] = None,
        mapping_type: Optional[str] = None,
        status: Optional[str] = None,
        is_active: Optional[bool] = None
    ) -> List[PaymentMapping]:
        """Get payment mappings with optional filtering and pagination"""
        query = self.db.query(PaymentMapping).options(joinedload(PaymentMapping.customer))
        
        if customer_id is not None:
            query = query.filter(PaymentMapping.customer_id == customer_id)
        
        if payment_provider is not None:
            query = query.filter(PaymentMapping.payment_provider == payment_provider)
        
        if mapping_type is not None:
            query = query.filter(PaymentMapping.mapping_type == mapping_type)
        
        if status is not None:
            query = query.filter(PaymentMapping.status == status)
        
        if is_active is not None:
            query = query.filter(PaymentMapping.is_active == is_active)
        
        return query.offset(skip).limit(limit).all()

    def get_payment_mapping_by_id(self, mapping_id: int) -> Optional[PaymentMapping]:
        """Get payment mapping by ID"""
        return self.db.query(PaymentMapping).options(
            joinedload(PaymentMapping.customer)
        ).filter(PaymentMapping.id == mapping_id).first()

    def get_payment_mapping_by_internal_id(self, internal_payment_id: str) -> Optional[PaymentMapping]:
        """Get payment mapping by internal payment ID"""
        return self.db.query(PaymentMapping).options(
            joinedload(PaymentMapping.customer)
        ).filter(PaymentMapping.internal_payment_id == internal_payment_id).first()

    def get_payment_mapping_by_external_id(self, external_payment_id: str, payment_provider: str) -> Optional[PaymentMapping]:
        """Get payment mapping by external payment ID and provider"""
        return self.db.query(PaymentMapping).options(
            joinedload(PaymentMapping.customer)
        ).filter(
            and_(
                PaymentMapping.external_payment_id == external_payment_id,
                PaymentMapping.payment_provider == payment_provider
            )
        ).first()

    def create_payment_mapping(self, mapping_data: PaymentMappingCreate) -> PaymentMapping:
        """Create a new payment mapping"""
        # Verify customer exists
        customer = self.db.query(Customer).filter(Customer.id == mapping_data.customer_id).first()
        if not customer:
            raise ValueError("Customer not found")

        # Check if mapping with same internal_payment_id already exists
        existing_mapping = self.get_payment_mapping_by_internal_id(mapping_data.internal_payment_id)
        if existing_mapping:
            raise ValueError("Payment mapping with this internal_payment_id already exists")

        # Check if mapping with same external_payment_id and provider already exists
        existing_external_mapping = self.get_payment_mapping_by_external_id(
            mapping_data.external_payment_id, 
            mapping_data.payment_provider
        )
        if existing_external_mapping:
            raise ValueError("Payment mapping with this external_payment_id and provider already exists")

        db_mapping = PaymentMapping(**mapping_data.model_dump())
        self.db.add(db_mapping)
        self.db.commit()
        self.db.refresh(db_mapping)
        return db_mapping

    def update_payment_mapping(self, mapping_id: int, mapping_data: PaymentMappingUpdate) -> Optional[PaymentMapping]:
        """Update payment mapping information"""
        db_mapping = self.get_payment_mapping_by_id(mapping_id)
        if not db_mapping:
            return None

        update_data = mapping_data.model_dump(exclude_unset=True)
        
        # Validate customer exists if updating customer_id
        if "customer_id" in update_data:
            customer = self.db.query(Customer).filter(Customer.id == update_data["customer_id"]).first()
            if not customer:
                raise ValueError("Customer not found")

        # Check for unique constraints
        if "internal_payment_id" in update_data:
            existing_mapping = self.get_payment_mapping_by_internal_id(update_data["internal_payment_id"])
            if existing_mapping and existing_mapping.id != mapping_id:
                raise ValueError("Internal payment ID already exists")

        if "external_payment_id" in update_data and "payment_provider" in update_data:
            existing_mapping = self.get_payment_mapping_by_external_id(
                update_data["external_payment_id"], 
                update_data["payment_provider"]
            )
            if existing_mapping and existing_mapping.id != mapping_id:
                raise ValueError("External payment ID and provider combination already exists")

        for field, value in update_data.items():
            setattr(db_mapping, field, value)

        self.db.commit()
        self.db.refresh(db_mapping)
        return db_mapping

    def delete_payment_mapping(self, mapping_id: int) -> bool:
        """Soft delete payment mapping by setting is_active to False"""
        db_mapping = self.get_payment_mapping_by_id(mapping_id)
        if not db_mapping:
            return False

        db_mapping.is_active = False
        self.db.commit()
        return True

    def hard_delete_payment_mapping(self, mapping_id: int) -> bool:
        """Hard delete payment mapping from database"""
        db_mapping = self.get_payment_mapping_by_id(mapping_id)
        if not db_mapping:
            return False

        self.db.delete(db_mapping)
        self.db.commit()
        return True

    def get_payment_mappings_count(
        self,
        customer_id: Optional[int] = None,
        payment_provider: Optional[str] = None,
        mapping_type: Optional[str] = None,
        status: Optional[str] = None,
        is_active: Optional[bool] = None
    ) -> int:
        """Get total count of payment mappings"""
        query = self.db.query(PaymentMapping)
        
        if customer_id is not None:
            query = query.filter(PaymentMapping.customer_id == customer_id)
        
        if payment_provider is not None:
            query = query.filter(PaymentMapping.payment_provider == payment_provider)
        
        if mapping_type is not None:
            query = query.filter(PaymentMapping.mapping_type == mapping_type)
        
        if status is not None:
            query = query.filter(PaymentMapping.status == status)
        
        if is_active is not None:
            query = query.filter(PaymentMapping.is_active == is_active)
        
        return query.count()

    def get_mappings_by_customer(self, customer_id: int, skip: int = 0, limit: int = 100) -> List[PaymentMapping]:
        """Get all payment mappings for a specific customer"""
        return self.db.query(PaymentMapping).options(
            joinedload(PaymentMapping.customer)
        ).filter(PaymentMapping.customer_id == customer_id).offset(skip).limit(limit).all()

    # Customer Mapping functions
    def create_mapping(self, data: CustomerMappingCreate) -> CustomerMapping:
        """Create a new customer mapping"""
        # Check if mapping already exists for this customer and provider
        existing_mapping = self.db.query(CustomerMapping).filter(
            and_(
                CustomerMapping.customer_id == data.customer_id,
                CustomerMapping.payment_provider == data.payment_provider
            )
        ).first()
        
        if existing_mapping:
            raise ValueError(f"Mapping already exists for customer {data.customer_id} with provider {data.payment_provider}")

        # Fetch provider customer ID from payment provider
        provider_customer_id = self.fetch_from_provider(data.payment_provider, data.customer_id)
        
        # Create new mapping
        db_mapping = CustomerMapping(
            customer_id=data.customer_id,
            payment_provider=data.payment_provider,
            provider_customer_id=provider_customer_id
        )
        
        self.db.add(db_mapping)
        self.db.commit()
        self.db.refresh(db_mapping)
        return db_mapping

    def get_mapping_by_customer(self, customer_id: str) -> Optional[CustomerMapping]:
        """Get customer mapping by customer ID"""
        return self.db.query(CustomerMapping).filter(
            CustomerMapping.customer_id == customer_id
        ).first()

    def get_mapping_by_customer_and_provider(self, customer_id: str, payment_provider: str) -> Optional[CustomerMapping]:
        """Get customer mapping by customer ID and payment provider"""
        return self.db.query(CustomerMapping).filter(
            and_(
                CustomerMapping.customer_id == customer_id,
                CustomerMapping.payment_provider == payment_provider
            )
        ).first()

    def fetch_from_provider(self, payment_provider: str, customer_id: str) -> str:
        """
        Dummy function to simulate calling payment provider APIs
        In a real implementation, this would make actual API calls to Stripe/Razorpay/PayPal
        """
        # Simulate API call delay
        import time
        time.sleep(0.1)
        
        # Generate dummy provider customer IDs based on provider
        provider_prefixes = {
            'stripe': 'cus_stripe_',
            'razorpay': 'cust_razorpay_',
            'paypal': 'paypal_cust_'
        }
        
        if payment_provider not in provider_prefixes:
            raise ValueError(f"Unsupported payment provider: {payment_provider}")
        
        # Generate a unique provider customer ID
        import uuid
        unique_id = str(uuid.uuid4()).replace('-', '')[:12]
        provider_customer_id = f"{provider_prefixes[payment_provider]}{unique_id}"
        
        # Log the simulated API call
        print(f"🔗 Simulated API call to {payment_provider.upper()}:")
        print(f"   Customer ID: {customer_id}")
        print(f"   Provider Customer ID: {provider_customer_id}")
        
        return provider_customer_id
