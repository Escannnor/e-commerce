# 🛒 EcommerceAPI

A production-grade e-commerce REST API built with **FastAPI**, **PostgreSQL**, **Redis**, and **Docker**.

---

## Table of Contents

1. [Features](#features)
2. [Prerequisites](#prerequisites)
3. [Installation](#installation)
   - [Option A — Docker (Recommended)](#option-a--docker-recommended)
   - [Option B — Local Python (No Docker)](#option-b--local-python-no-docker)
4. [Running the App](#running-the-app)
5. [Database Migrations](#database-migrations)
6. [Usage Guide](#usage-guide)
7. [API Reference](#api-reference)
8. [Running Tests](#running-tests)
9. [Project Structure](#project-structure)
10. [Tech Stack](#tech-stack)

---

## Features

- ✅ **JWT Auth** — access token + refresh token flow
- ✅ **Role-based access** — user vs admin permissions
- ✅ **Products** — CRUD, pagination, search, category filter
- ✅ **Orders** — place orders with stock validation, status lifecycle
- ✅ **Redis caching** — product cache with automatic invalidation
- ✅ **Async throughout** — SQLAlchemy 2.0 async + asyncpg
- ✅ **Docker** — one-command local setup
- ✅ **CI/CD** — GitHub Actions with test + coverage gate

---

## Prerequisites

### For Docker (Option A)

| Tool | Version | Download |
|------|---------|---------|
| Docker Desktop | 24+ | https://docs.docker.com/get-docker |
| Git | any | https://git-scm.com |

That's it — Docker handles Python, PostgreSQL, and Redis for you.

### For Local Python (Option B)

| Tool | Version | Download |
|------|---------|---------|
| Python | 3.12+ | https://python.org/downloads |
| PostgreSQL | 16+ | https://postgresql.org/download |
| Redis | 7+ | https://redis.io/download |
| Git | any | https://git-scm.com |

---

## Installation

### Option A — Docker (Recommended)

No Python, PostgreSQL, or Redis setup needed. Docker spins everything up for you.

```bash
# 1. Clone the repository
git clone https://github.com/your-username/ecommerce-api.git
cd ecommerce-api

# 2. Copy the environment file
cp .env.example .env

# 3. Build and start all services (API + PostgreSQL + Redis)
docker compose up --build
```

Wait for this line before using the API:
```
INFO:     Application startup complete.
```

The API is now live at **http://localhost:8000**.
Interactive docs (Swagger UI): **http://localhost:8000/api/v1/docs**

**Common Docker commands:**
```bash
# Run in background
docker compose up -d

# View logs
docker compose logs -f api

# Stop all services
docker compose down

# Stop and wipe the database (full reset)
docker compose down -v

# Rebuild after changing requirements.txt
docker compose up --build
```

---

### Option B — Local Python (No Docker)

Use this if you prefer to run without Docker.

#### 1. Install PostgreSQL

**Windows:**
1. Download the installer from https://www.postgresql.org/download/windows
2. Run it, set a password for the `postgres` user (write it down), keep port `5432`
3. Open **SQL Shell (psql)** from the Start menu after install

**macOS:**
```bash
brew install postgresql@16
brew services start postgresql@16
```

**Ubuntu/Debian:**
```bash
sudo apt update && sudo apt install -y postgresql postgresql-contrib
sudo systemctl start postgresql && sudo systemctl enable postgresql
```

**Create the database (all platforms) — run inside psql:**
```sql
CREATE USER ecom WITH PASSWORD 'ecom';
CREATE DATABASE ecommerce OWNER ecom;
GRANT ALL PRIVILEGES ON DATABASE ecommerce TO ecom;
\q
```

#### 2. Install Redis

**Windows:** Use WSL or download Memurai from https://www.memurai.com

**macOS:**
```bash
brew install redis && brew services start redis
```

**Ubuntu/Debian:**
```bash
sudo apt install -y redis-server && sudo systemctl start redis
```

Verify: `redis-cli ping` → should respond `PONG`

#### 3. Clone, install, and configure

```bash
git clone https://github.com/your-username/ecommerce-api.git
cd ecommerce-api

# Create and activate virtual environment
python -m venv venv
source venv/bin/activate        # macOS/Linux
venv\Scripts\activate           # Windows

# Install dependencies
pip install -r requirements.txt

# Copy and edit environment file
cp .env.example .env
```

Open `.env` and set:
```env
SECRET_KEY=any-long-random-string-here
DATABASE_URL=postgresql+asyncpg://ecom:ecom@localhost:5432/ecommerce
REDIS_URL=redis://localhost:6379/0
```

---

## Running the App

### With Docker

```bash
docker compose up
# API available at http://localhost:8000
```

### Without Docker

```bash
# Activate virtual environment first
source venv/bin/activate   # macOS/Linux
venv\Scripts\activate      # Windows

# Apply database migrations
alembic upgrade head

# Start the server
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Verify it's running

```bash
curl http://localhost:8000/health
# → {"status":"healthy","version":"1.0.0"}
```

- **Swagger UI:** http://localhost:8000/api/v1/docs
- **ReDoc:** http://localhost:8000/api/v1/redoc

---

## Database Migrations

```bash
# Apply all migrations (required on first run without Docker)
alembic upgrade head

# Create a new migration after changing a model
alembic revision --autogenerate -m "describe the change"

# Roll back the last migration
alembic downgrade -1

# View migration history
alembic history
```

> With Docker, migrations run automatically on startup.

---

## Usage Guide

You can test all endpoints via the **Swagger UI** at http://localhost:8000/api/v1/docs (click "Try it out" on any endpoint), or use `curl` as shown below.

### 1. Register & Login

```bash
# Register
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "jane@example.com", "full_name": "Jane Doe", "password": "securepass123"}'

# Login
curl -X POST http://localhost:8000/api/v1/auth/login \
  -F "username=jane@example.com" \
  -F "password=securepass123"

# Save your token
TOKEN="paste-your-access_token-here"

# Refresh an expired token
curl -X POST http://localhost:8000/api/v1/auth/refresh \
  -H "Content-Type: application/json" \
  -d '{"refresh_token": "your-refresh-token"}'
```

### 2. Browse Products

```bash
curl http://localhost:8000/api/v1/products/
curl "http://localhost:8000/api/v1/products/?category=electronics"
curl "http://localhost:8000/api/v1/products/?search=wireless"
curl "http://localhost:8000/api/v1/products/?page=2&size=10"
curl http://localhost:8000/api/v1/products/1
```

### 3. Place an Order

```bash
curl -X POST http://localhost:8000/api/v1/orders/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "shipping_address": "42 Lagos Island, Lagos, Nigeria",
    "items": [
      {"product_id": 1, "quantity": 2},
      {"product_id": 3, "quantity": 1}
    ]
  }'
```

### 4. Check Orders

```bash
curl http://localhost:8000/api/v1/orders/ -H "Authorization: Bearer $TOKEN"
curl http://localhost:8000/api/v1/orders/1 -H "Authorization: Bearer $TOKEN"
```

### 5. Admin Actions

Grant admin via SQL:
```sql
-- Connect: psql -U ecom -d ecommerce -h localhost
UPDATE users SET is_admin = true WHERE email = 'jane@example.com';
```

Then log in again to get a fresh token:
```bash
# Create a product (admin only)
curl -X POST http://localhost:8000/api/v1/products/ \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name": "Wireless Mouse", "sku": "MS-001", "price": "29.99", "stock": 150, "category": "electronics"}'

# Update order status (admin only)
# Status flow: pending → confirmed → processing → shipped → delivered
curl -X PATCH http://localhost:8000/api/v1/orders/1/status \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"status": "shipped"}'
```

---

## API Reference

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/health` | — | Health check |
| POST | `/api/v1/auth/register` | — | Register a new user |
| POST | `/api/v1/auth/login` | — | Login, returns JWT tokens |
| POST | `/api/v1/auth/refresh` | — | Refresh access token |
| GET | `/api/v1/users/me` | User | Get my profile |
| PATCH | `/api/v1/users/me` | User | Update my profile |
| GET | `/api/v1/products/` | — | List products (paginated) |
| GET | `/api/v1/products/{id}` | — | Get product by ID |
| POST | `/api/v1/products/` | Admin | Create a product |
| PATCH | `/api/v1/products/{id}` | Admin | Update a product |
| DELETE | `/api/v1/products/{id}` | Admin | Soft-delete a product |
| POST | `/api/v1/orders/` | User | Place an order |
| GET | `/api/v1/orders/` | User | List my orders |
| GET | `/api/v1/orders/{id}` | User | Get order detail |
| PATCH | `/api/v1/orders/{id}/status` | Admin | Update order status |

---

## Running Tests

```bash
# Unit tests — fast, no database needed
pytest tests/unit/ -v

# Integration tests — requires PostgreSQL + Redis running
pytest tests/integration/ -v

# All tests with coverage summary
pytest --cov=app --cov-report=term-missing

# HTML coverage report
pytest --cov=app --cov-report=html
open htmlcov/index.html
```

---

## Project Structure

```
ecommerce-api/
├── app/
│   ├── api/v1/endpoints/     # Route handlers: auth, users, products, orders
│   ├── core/                 # Config (Pydantic Settings), JWT security, logging
│   ├── db/                   # Async SQLAlchemy engine, session, Redis cache
│   ├── models/               # ORM models: User, Product, Order, OrderItem
│   ├── schemas/              # Pydantic request/response schemas
│   ├── services/             # Business logic layer
│   └── main.py               # App entry point, middleware, lifespan
├── tests/
│   ├── unit/                 # Fast isolated service tests (no DB)
│   └── integration/          # Full HTTP tests against real database
├── .github/workflows/ci.yml  # GitHub Actions CI pipeline
├── .env.example              # Environment variable template
├── alembic.ini               # Database migration config
├── docker-compose.yml        # Local dev: API + PostgreSQL + Redis
├── Dockerfile                # Container image definition
└── requirements.txt          # Python dependencies
```

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Framework | FastAPI 0.115 |
| ORM | SQLAlchemy 2.0 (async) |
| Database | PostgreSQL 16 |
| Cache | Redis 7 |
| Auth | JWT via python-jose + passlib/bcrypt |
| Migrations | Alembic |
| Validation | Pydantic v2 |
| Testing | pytest + pytest-asyncio + httpx |
| CI/CD | GitHub Actions |
| Containerisation | Docker + Docker Compose |
