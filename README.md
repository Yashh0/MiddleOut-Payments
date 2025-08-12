# Payment Mapping API

A FastAPI-based REST API for managing payment mappings and customer data with PostgreSQL database.

## 🚀 Features

- **FastAPI** with automatic API documentation
- **SQLAlchemy ORM** with PostgreSQL database
- **Alembic** for database migrations
- **Pydantic** for data validation and serialization
- **Modular architecture** with clear separation of concerns
- **RESTful API** with proper error handling
- **CORS support** for frontend integration
- **Environment-based configuration**

## 📁 Project Structure

```
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application entry point
│   ├── config.py            # Configuration settings
│   ├── db.py                # Database configuration
│   ├── models/              # SQLAlchemy models
│   │   ├── __init__.py
│   │   ├── customer.py      # Customer model
│   │   └── payment_mapping.py # Payment mapping model
│   ├── schemas/             # Pydantic schemas
│   │   ├── __init__.py
│   │   ├── customer.py      # Customer schemas
│   │   └── payment_mapping.py # Payment mapping schemas
│   ├── services/            # Business logic layer
│   │   ├── __init__.py
│   │   ├── customer_service.py
│   │   └── payment_mapping_service.py
│   └── routes/              # API routes
│       ├── __init__.py
│       ├── customers.py     # Customer endpoints
│       └── payment_mappings.py # Payment mapping endpoints
├── alembic/                 # Database migrations
│   ├── env.py
│   ├── script.py.mako
│   └── versions/
├── requirements.txt         # Python dependencies
├── alembic.ini             # Alembic configuration
├── env.example             # Environment variables example
└── README.md               # This file
```

## 🛠️ Prerequisites

- Python 3.10 or higher
- PostgreSQL database
- pip (Python package manager)

## 📦 Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd payment-mapping-api
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp env.example .env
   ```
   
   Edit `.env` file with your database credentials:
   ```env
   DATABASE_URL=postgresql://username:password@localhost:5432/payment_mapping
   DEBUG=true
   ```

5. **Set up the database**
   ```bash
   # Create database (using psql or your preferred method)
   createdb payment_mapping
   
   # Run migrations
   alembic upgrade head
   ```

## 🚀 Running the Application

### Development Mode
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Production Mode
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### Using Python directly
```bash
python -m app.main
```

## 📚 API Documentation

Once the application is running, you can access:

- **Interactive API docs (Swagger UI)**: http://localhost:8000/docs
- **Alternative API docs (ReDoc)**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

## 🗄️ Database Schema

### Customer Model
```sql
CREATE TABLE customers (
    id SERIAL PRIMARY KEY,
    external_id VARCHAR UNIQUE NOT NULL,
    name VARCHAR NOT NULL,
    email VARCHAR UNIQUE NOT NULL,
    phone VARCHAR,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE
);
```

### Payment Mapping Model
```sql
CREATE TABLE payment_mappings (
    id SERIAL PRIMARY KEY,
    customer_id INTEGER REFERENCES customers(id),
    payment_provider VARCHAR NOT NULL,
    external_payment_id VARCHAR NOT NULL,
    internal_payment_id VARCHAR UNIQUE NOT NULL,
    mapping_type VARCHAR NOT NULL,
    status VARCHAR DEFAULT 'active',
    metadata TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE
);
```

## 📋 API Endpoints

### Health Check
- `GET /health` - Server health status

### Customers
- `GET /api/v1/customers` - Get all customers (with pagination and filtering)
- `GET /api/v1/customers/{customer_id}` - Get customer by ID
- `POST /api/v1/customers` - Create new customer
- `PUT /api/v1/customers/{customer_id}` - Update customer
- `DELETE /api/v1/customers/{customer_id}` - Soft delete customer
- `DELETE /api/v1/customers/{customer_id}/hard` - Hard delete customer
- `GET /api/v1/customers/external/{external_id}` - Get customer by external ID
- `GET /api/v1/customers/email/{email}` - Get customer by email

### Payment Mappings
- `GET /api/v1/payment-mappings` - Get all payment mappings (with pagination and filtering)
- `GET /api/v1/payment-mappings/{mapping_id}` - Get payment mapping by ID
- `POST /api/v1/payment-mappings` - Create new payment mapping
- `PUT /api/v1/payment-mappings/{mapping_id}` - Update payment mapping
- `DELETE /api/v1/payment-mappings/{mapping_id}` - Soft delete payment mapping
- `DELETE /api/v1/payment-mappings/{mapping_id}/hard` - Hard delete payment mapping
- `GET /api/v1/payment-mappings/internal/{internal_payment_id}` - Get by internal payment ID
- `GET /api/v1/payment-mappings/external/{external_payment_id}/{payment_provider}` - Get by external ID and provider
- `GET /api/v1/payment-mappings/customer/{customer_id}` - Get mappings by customer

## 🗃️ Database Migrations

### Initialize Alembic (first time only)
```bash
alembic init alembic
```

### Create a new migration
```bash
alembic revision --autogenerate -m "Description of changes"
```

### Apply migrations
```bash
alembic upgrade head
```

### Rollback migrations
```bash
alembic downgrade -1
```

### View migration history
```bash
alembic history
```

## 🧪 Testing

### Install test dependencies
```bash
pip install pytest pytest-asyncio httpx
```

### Run tests
```bash
pytest
```

### Run tests with coverage
```bash
pytest --cov=app
```

## 🔧 Configuration

### Environment Variables
- `DATABASE_URL` - PostgreSQL connection string
- `DEBUG` - Enable debug mode (default: false)
- `HOST` - Server host (default: 0.0.0.0)
- `PORT` - Server port (default: 8000)
- `CORS_ORIGINS` - Allowed CORS origins
- `SECRET_KEY` - Secret key for JWT tokens
- `API_TITLE` - API title for documentation
- `API_DESCRIPTION` - API description
- `API_VERSION` - API version

### Database Configuration
The application uses SQLAlchemy with PostgreSQL. Make sure to:
1. Install PostgreSQL
2. Create a database
3. Update the `DATABASE_URL` in your `.env` file
4. Run migrations with `alembic upgrade head`

## 🚀 Deployment

### Using Docker (recommended)
```dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Using Gunicorn (production)
```bash
pip install gunicorn
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

## 📝 License

This project is licensed under the MIT License.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📞 Support

For support and questions, please open an issue in the repository.
