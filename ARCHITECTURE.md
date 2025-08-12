# 🏗️ Payment Mapping API - Architecture & Flow Documentation

## 📋 Table of Contents
- [System Overview](#system-overview)
- [Architecture Design](#architecture-design)
- [Data Flow](#data-flow)
- [Database Schema](#database-schema)
- [API Design](#api-design)
- [Service Layer](#service-layer)
- [Payment Provider Integration](#payment-provider-integration)
- [Security & Configuration](#security--configuration)
- [Deployment Architecture](#deployment-architecture)

---

## 🎯 System Overview

The **Payment Mapping API** is a FastAPI-based service designed to manage customer mappings across multiple payment providers (Stripe, Razorpay, PayPal). It acts as a middleware layer that maintains relationships between internal customer IDs and external payment provider customer IDs.

### **Core Purpose:**
- **Customer Mapping Management**: Store and retrieve customer mappings across payment providers
- **Provider Abstraction**: Provide a unified interface for multiple payment providers
- **Data Consistency**: Ensure consistent customer identification across systems
- **Scalability**: Support multiple payment providers with extensible architecture

---

## 🏛️ Architecture Design

### **Layered Architecture Pattern**

```
┌─────────────────────────────────────────────────────────────┐
│                    Presentation Layer                       │
│  ┌─────────────────┐  ┌─────────────────┐  ┌──────────────┐ │
│  │   FastAPI App   │  │   API Routes    │  │  Middleware  │ │
│  └─────────────────┘  └─────────────────┘  └──────────────┘ │
└─────────────────────────────────────────────────────────────┘
                                │
┌─────────────────────────────────────────────────────────────┐
│                     Business Logic Layer                    │
│  ┌─────────────────┐  ┌─────────────────┐  ┌──────────────┐ │
│  │ CustomerService │  │PaymentMappingSvc│  │  Validation  │ │
│  └─────────────────┘  └─────────────────┘  └──────────────┘ │
└─────────────────────────────────────────────────────────────┘
                                │
┌─────────────────────────────────────────────────────────────┐
│                      Data Access Layer                      │
│  ┌─────────────────┐  ┌─────────────────┐  ┌──────────────┐ │
│  │   SQLAlchemy    │  │     Alembic     │  │   Database   │ │
│  └─────────────────┘  └─────────────────┘  └──────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

### **Key Architectural Principles:**

1. **Separation of Concerns**: Clear boundaries between layers
2. **Dependency Injection**: Services injected via FastAPI dependencies
3. **Repository Pattern**: Data access abstracted through services
4. **Configuration Management**: Centralized settings with environment support
5. **Error Handling**: Consistent error responses across layers

---

## 🔄 Data Flow

### **Customer Mapping Creation Flow**

```mermaid
sequenceDiagram
    participant Client
    participant FastAPI
    participant Router
    participant Service
    participant Provider
    participant Database

    Client->>FastAPI: POST /api/v1/payment-mappings/mappings
    FastAPI->>Router: Route to create_customer_mapping()
    Router->>Service: PaymentMappingService.create_mapping()
    
    Service->>Service: Validate input data
    Service->>Database: Check for existing mapping
    Database-->>Service: Return existing mapping (if any)
    
    Service->>Provider: fetch_from_provider()
    Provider-->>Service: Return provider_customer_id
    
    Service->>Database: Create new mapping
    Database-->>Service: Return created mapping
    Service-->>Router: Return CustomerMappingResponse
    Router-->>FastAPI: Return HTTP 201
    FastAPI-->>Client: Return JSON response
```

### **Customer Mapping Retrieval Flow**

```mermaid
sequenceDiagram
    participant Client
    participant FastAPI
    participant Router
    participant Service
    participant Database

    Client->>FastAPI: GET /api/v1/payment-mappings/mappings/{customer_id}
    FastAPI->>Router: Route to get_customer_mapping()
    Router->>Service: PaymentMappingService.get_mapping_by_customer()
    Service->>Database: Query customer_mappings table
    Database-->>Service: Return mapping data
    Service-->>Router: Return CustomerMappingResponse
    Router-->>FastAPI: Return HTTP 200
    FastAPI-->>Client: Return JSON response
```

---

## 🗄️ Database Schema

### **Core Tables**

#### **1. customer_mappings**
```sql
CREATE TABLE customer_mappings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id VARCHAR NOT NULL,           -- Internal customer ID
    payment_provider VARCHAR NOT NULL,      -- 'stripe', 'razorpay', 'paypal'
    provider_customer_id VARCHAR NOT NULL,  -- External provider customer ID
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME
);

-- Indexes
CREATE INDEX ix_customer_mappings_customer_id ON customer_mappings(customer_id);
CREATE INDEX ix_customer_mappings_id ON customer_mappings(id);
```

#### **2. customers**
```sql
CREATE TABLE customers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    external_id VARCHAR NOT NULL UNIQUE,    -- External system customer ID
    name VARCHAR NOT NULL,
    email VARCHAR NOT NULL UNIQUE,
    phone VARCHAR,
    is_active BOOLEAN DEFAULT TRUE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME
);
```

#### **3. payment_mappings**
```sql
CREATE TABLE payment_mappings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL,           -- Foreign key to customers.id
    payment_provider VARCHAR NOT NULL,
    external_payment_id VARCHAR NOT NULL,   -- Provider payment ID
    internal_payment_id VARCHAR NOT NULL UNIQUE, -- Internal payment ID
    mapping_type VARCHAR NOT NULL,          -- 'subscription', 'one_time', 'refund'
    status VARCHAR DEFAULT 'active',
    mapping_metadata TEXT,                  -- JSON metadata
    is_active BOOLEAN DEFAULT TRUE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME,
    FOREIGN KEY (customer_id) REFERENCES customers(id)
);
```

### **Database Relationships**

```mermaid
erDiagram
    CUSTOMERS ||--o{ PAYMENT_MAPPINGS : has
    CUSTOMER_MAPPINGS {
        int id PK
        string customer_id
        string payment_provider
        string provider_customer_id
        datetime created_at
        datetime updated_at
    }
    CUSTOMERS {
        int id PK
        string external_id UK
        string name
        string email UK
        string phone
        boolean is_active
        datetime created_at
        datetime updated_at
    }
    PAYMENT_MAPPINGS {
        int id PK
        int customer_id FK
        string payment_provider
        string external_payment_id
        string internal_payment_id UK
        string mapping_type
        string status
        text mapping_metadata
        boolean is_active
        datetime created_at
        datetime updated_at
    }
```

---

## 🔌 API Design

### **RESTful API Structure**

```
/api/v1/
├── / (Root)                    # Health check
├── /health                     # Detailed health check
├── /docs                       # Swagger documentation
├── /redoc                      # ReDoc documentation
├── /customers/                 # Customer management
│   ├── GET /                   # List customers
│   ├── POST /                  # Create customer
│   ├── GET /{id}               # Get customer by ID
│   ├── PUT /{id}               # Update customer
│   └── DELETE /{id}            # Delete customer
└── /payment-mappings/          # Payment mapping management
    ├── GET /                   # List payment mappings
    ├── POST /                  # Create payment mapping
    ├── GET /{id}               # Get payment mapping by ID
    ├── PUT /{id}               # Update payment mapping
    ├── DELETE /{id}            # Delete payment mapping
    ├── /mappings               # Customer mapping endpoints
    │   ├── POST /              # Create customer mapping
    │   ├── GET /{customer_id}  # Get customer mapping
    │   └── GET /{customer_id}/{provider} # Get by customer & provider
    └── /customer/{customer_id} # Get mappings by customer
```

### **API Response Patterns**

#### **Success Response**
```json
{
  "id": 1,
  "customer_id": "client_12345",
  "payment_provider": "stripe",
  "provider_customer_id": "cus_stripe_a1b2c3d4e5f6",
  "created_at": "2024-01-01T12:00:00Z"
}
```

#### **Error Response**
```json
{
  "detail": "Customer mapping not found"
}
```

#### **Paginated Response**
```json
{
  "payment_mappings": [...],
  "total": 100,
  "page": 1,
  "size": 20
}
```

---

## 🛠️ Service Layer

### **Service Architecture**

```python
# Service Layer Responsibilities:
# 1. Business Logic
# 2. Data Validation
# 3. External API Integration
# 4. Database Operations
# 5. Error Handling
```

#### **PaymentMappingService**
```python
class PaymentMappingService:
    def create_mapping(self, data: CustomerMappingCreate) -> CustomerMapping:
        # 1. Validate input
        # 2. Check for duplicates
        # 3. Call payment provider API
        # 4. Store in database
        # 5. Return response
    
    def get_mapping_by_customer(self, customer_id: str) -> Optional[CustomerMapping]:
        # 1. Query database
        # 2. Return mapping or None
    
    def fetch_from_provider(self, payment_provider: str, customer_id: str) -> str:
        # 1. Simulate API call to payment provider
        # 2. Generate provider customer ID
        # 3. Return provider customer ID
```

### **Service Dependencies**

```mermaid
graph TD
    A[FastAPI App] --> B[Router]
    B --> C[Service Layer]
    C --> D[Database Layer]
    C --> E[Payment Provider APIs]
    
    F[Configuration] --> A
    F --> C
    F --> D
```

---

## 🔗 Payment Provider Integration

### **Provider Abstraction Pattern**

```python
# Current Implementation (Simulated)
def fetch_from_provider(payment_provider: str, customer_id: str) -> str:
    provider_prefixes = {
        'stripe': 'cus_stripe_',
        'razorpay': 'cust_razorpay_',
        'paypal': 'paypal_cust_'
    }
    
    # Generate unique provider customer ID
    unique_id = str(uuid.uuid4()).replace('-', '')[:12]
    return f"{provider_prefixes[payment_provider]}{unique_id}"
```

### **Future Provider Integration**

```python
# Planned Implementation
class PaymentProviderInterface:
    def create_customer(self, customer_data: dict) -> str:
        pass
    
    def get_customer(self, customer_id: str) -> dict:
        pass

class StripeProvider(PaymentProviderInterface):
    def create_customer(self, customer_data: dict) -> str:
        # Real Stripe API integration
        pass

class RazorpayProvider(PaymentProviderInterface):
    def create_customer(self, customer_data: dict) -> str:
        # Real Razorpay API integration
        pass
```

### **Provider Configuration**

```python
# app/config.py
class Settings(BaseSettings):
    # Payment Provider API Keys
    stripe_secret_key: str
    stripe_publishable_key: str
    razorpay_key_id: str
    razorpay_key_secret: str
    paypal_client_id: str
    paypal_client_secret: str
```

---

## 🔒 Security & Configuration

### **Security Measures**

1. **Environment Variables**: Sensitive data stored in `.env` files
2. **CORS Configuration**: Controlled cross-origin requests
3. **Input Validation**: Pydantic models for request validation
4. **Error Handling**: Sanitized error messages in production
5. **Database Security**: Parameterized queries via SQLAlchemy

### **Configuration Management**

```python
# Configuration Hierarchy:
# 1. Environment Variables (highest priority)
# 2. .env file
# 3. Default values (lowest priority)
```

### **Environment Variables**

```bash
# Database
DATABASE_URL=sqlite:///./payment_mapping.db

# API Settings
API_TITLE=Payment Mapping API
API_VERSION=1.0.0
DEBUG=false

# Payment Providers
STRIPE_SECRET_KEY=sk_test_...
RAZORPAY_KEY_ID=rzp_test_...
PAYPAL_CLIENT_ID=dummy_...

# Security
SECRET_KEY=your-secret-key-here
CORS_ORIGINS=["http://localhost:3000"]
```

---

## 🚀 Deployment Architecture

### **Development Environment**

```
┌─────────────────────────────────────────────────────────────┐
│                    Development Setup                        │
│  ┌─────────────────┐  ┌─────────────────┐  ┌──────────────┐ │
│  │   FastAPI App   │  │   SQLite DB     │  │   Alembic    │ │
│  │   (Uvicorn)     │  │   (Local)       │  │   Migrations │ │
│  └─────────────────┘  └─────────────────┘  └──────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

### **Production Environment**

```
┌─────────────────────────────────────────────────────────────┐
│                    Production Setup                         │
│  ┌─────────────────┐  ┌─────────────────┐  ┌──────────────┐ │
│  │   Load Balancer │  │   FastAPI App   │  │  PostgreSQL  │ │
│  │   (Nginx)       │  │   (Multiple)    │  │   Database   │ │
│  └─────────────────┘  └─────────────────┘  └──────────────┘ │
│  ┌─────────────────┐  ┌─────────────────┐  ┌──────────────┐ │
│  │   Redis Cache   │  │   Monitoring    │  │   Logging    │ │
│  │   (Optional)    │  │   (Prometheus)  │  │   (ELK)      │ │
│  └─────────────────┘  └─────────────────┘  └──────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

### **Containerization**

```dockerfile
# Dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
RUN alembic upgrade head

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### **Deployment Options**

1. **Docker Compose**: Local development and testing
2. **Kubernetes**: Production orchestration
3. **Cloud Platforms**: AWS ECS, Google Cloud Run, Azure Container Instances
4. **Serverless**: AWS Lambda, Google Cloud Functions

---

## 📊 Monitoring & Observability

### **Health Checks**

- **Root Endpoint**: Basic application status
- **Health Endpoint**: Database connectivity test
- **Metrics Endpoint**: Application metrics (planned)

### **Logging Strategy**

```python
# Structured logging with correlation IDs
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

### **Error Tracking**

- **Exception Handling**: Global exception handlers
- **Error Logging**: Structured error logs
- **Monitoring**: Integration with external monitoring tools

---

## 🔄 Migration Strategy

### **Database Migrations**

```bash
# Generate migration
alembic revision --autogenerate -m "Description"

# Apply migration
alembic upgrade head

# Rollback migration
alembic downgrade -1
```

### **API Versioning**

- **URL Versioning**: `/api/v1/`, `/api/v2/`
- **Header Versioning**: `Accept: application/vnd.api+json;version=1`
- **Backward Compatibility**: Maintained through careful schema evolution

---

## 🧪 Testing Strategy

### **Test Pyramid**

```
        ┌─────────────┐
        │   E2E Tests │ (Few)
        └─────────────┘
    ┌─────────────────────┐
    │  Integration Tests  │ (Some)
    └─────────────────────┘
┌─────────────────────────────┐
│      Unit Tests             │ (Many)
└─────────────────────────────┘
```

### **Testing Layers**

1. **Unit Tests**: Service layer, utilities
2. **Integration Tests**: API endpoints, database operations
3. **E2E Tests**: Complete user workflows
4. **Performance Tests**: Load testing, stress testing

---

## 📈 Scalability Considerations

### **Horizontal Scaling**

- **Stateless Design**: No session state stored in application
- **Database Connection Pooling**: Efficient database connections
- **Caching Strategy**: Redis for frequently accessed data
- **Load Balancing**: Multiple application instances

### **Performance Optimization**

- **Database Indexing**: Optimized queries
- **Pagination**: Large dataset handling
- **Async Operations**: Non-blocking I/O
- **Connection Pooling**: Database and HTTP connections

---

## 🔮 Future Enhancements

### **Planned Features**

1. **Real Payment Provider Integration**: Replace dummy functions
2. **Webhook Support**: Payment provider event handling
3. **Audit Logging**: Complete operation history
4. **Rate Limiting**: API usage control
5. **Authentication & Authorization**: JWT-based security
6. **Multi-tenancy**: Support for multiple organizations

### **Technical Improvements**

1. **GraphQL API**: Alternative to REST
2. **Event Sourcing**: Complete audit trail
3. **CQRS Pattern**: Separate read/write models
4. **Microservices**: Service decomposition
5. **API Gateway**: Centralized API management

---

## 📚 Additional Resources

- **FastAPI Documentation**: https://fastapi.tiangolo.com/
- **SQLAlchemy Documentation**: https://docs.sqlalchemy.org/
- **Alembic Documentation**: https://alembic.sqlalchemy.org/
- **Pydantic Documentation**: https://pydantic-docs.helpmanual.io/

---

*This architecture document provides a comprehensive overview of the Payment Mapping API system design, implementation details, and future considerations.*
