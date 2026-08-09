# 🛒 EcommerceAPI

A production-style e-commerce REST API built with **FastAPI**, **PostgreSQL**, **Redis**, and **Docker**. Fully async, JWT-secured, with role-based access control, stock-aware order processing, and an automated test suite.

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
9. [Docker Command Reference](#docker-command-reference)
10. [Troubleshooting](#troubleshooting)
11. [Project Structure](#project-structure)
12. [Tech Stack](#tech-stack)

---

## Features

- ✅ **JWT Auth** — access token + refresh token flow
- ✅ **Role-based access** — user vs admin permissions, enforced on write endpoints
- ✅ **Products** — CRUD, pagination, search, category filter
- ✅ **Orders** — place orders with live stock validation, automatic stock decrement, overselling prevention, and status lifecycle (pending → confirmed → processing → shipped → delivered / cancelled)
- ✅ **Stock restoration** — cancelling an order restores reserved stock
- ✅ **Redis caching** — product cache with automatic invalidation on write
- ✅ **Async throughout** — SQLAlchemy 2.0 async + asyncpg
- ✅ **Docker** — one-command local setup (API + PostgreSQL + Redis)
- ✅ **Automated tests** — 4 unit tests + 5 integration tests, all passing
- ✅ **CI/CD** — GitHub Actions runs the full test suite with coverage gate on every push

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

# 2. Start all services (API + PostgreSQL + Redis)
docker compose up --build
```

> **Note:** When running via Docker, database and Redis credentials come directly from `docker-compose.yml`, not from a `.env` file. `.env` is only read when running the app locally without Docker (Option B below).

Wait for this line before using the API:
```
INFO:     Application startup complete.
```

The API is now live at **http://localhost:8000**.
Interactive docs (Swagger UI): **http://localhost:8000/api/v1/docs**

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

Open `.env` and set real values (a starter `.env.example` is included in the repo):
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

> With Docker, tables are created automatically on startup via the app's lifespan handler.

---

## Usage Guide

You can test all endpoints via the **Swagger UI** at http://localhost:8000/api/v1/docs (click "Try it out" on any endpoint — use the **Authorize** button to log in once and have your token applied to every subsequent request automatically), or use `curl` as shown below.

### 1. Register & Login

```bash
# Register
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "jane@example.com", "full_name": "Jane Doe", "password": "securepass123"}'

# Login (note: this endpoint expects form data, not JSON)
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=jane@example.com&password=securepass123"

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

> **Note the trailing slash** on `/products/` — the route is registered with one, and requests without it can behave unexpectedly.

### 3. Place an Order

```bash
curl -X POST http://localhost:8000/api/v1/orders/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "shipping_address": "42 Lagos Island, Lagos, Nigeria",
    "items": [
      {"product_id": 1, "quantity": 2}
    ]
  }'
```

Orders validate stock in real time — ordering more than what's in stock returns a clear `400` error (`"Insufficient stock for '<product>'. Available: N"`) instead of failing silently.

### 4. Check Orders

```bash
curl http://localhost:8000/api/v1/orders/ -H "Authorization: Bearer $TOKEN"
curl http://localhost:8000/api/v1/orders/1 -H "Authorization: Bearer $TOKEN"
```

### 5. Admin Actions

Grant admin via SQL:
```sql
-- Connect: docker exec -it ecommerce-api-db-1 psql -U ecom -d ecommerce
UPDATE users SET is_admin = true WHERE email = 'jane@example.com';
```

Then **log in again** to get a fresh token — the `is_admin` flag is baked into the JWT at login time, so an old token won't reflect the change.

```bash
# Create a product (admin only)
curl -X POST http://localhost:8000/api/v1/products/ \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name": "Wireless Mouse", "sku": "MS-001", "price": "29.99", "stock": 150, "category": "electronics"}'

# Update order status (admin only)
# Status flow: pending → confirmed → processing → shipped → delivered → cancelled
curl -X PATCH http://localhost:8000/api/v1/orders/1/status \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"status": "confirmed"}'
```

Setting status to `cancelled` automatically restores the order's reserved stock back to the product.

---

## API Reference

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/health` | — | Health check |
| POST | `/api/v1/auth/register` | — | Register a new user |
| POST | `/api/v1/auth/login` | — | Login (form data), returns JWT tokens |
| POST | `/api/v1/auth/refresh` | — | Exchange a refresh token for a new token pair |
| GET | `/api/v1/users/me` | User | Get my profile |
| PATCH | `/api/v1/users/me` | User | Update my profile |
| GET | `/api/v1/products/` | — | List products (paginated, filterable) |
| GET | `/api/v1/products/{id}` | — | Get product by ID |
| POST | `/api/v1/products/` | Admin | Create a product |
| PATCH | `/api/v1/products/{id}` | Admin | Update a product |
| DELETE | `/api/v1/products/{id}` | Admin | Soft-delete a product |
| POST | `/api/v1/orders/` | User | Place an order (validates + reserves stock) |
| GET | `/api/v1/orders/` | User | List my orders |
| GET | `/api/v1/orders/{id}` | User (owner) / Admin | Get order detail |
| PATCH | `/api/v1/orders/{id}/status` | Admin | Update order status (restores stock on cancellation) |

---

## Running Tests

Tests run inside the API container, where all dependencies are already installed:

```bash
# Unit tests — fast, mocked, no live database needed
docker exec -it ecommerce-api-api-1 pytest tests/unit/ -v

# Integration tests — hits a real Postgres test database
docker exec -it ecommerce-api-api-1 pytest tests/integration/ -v

# All tests with coverage summary
docker exec -it ecommerce-api-api-1 pytest --cov=app --cov-report=term-missing
```

> **First-time setup:** integration tests use a separate database, `ecommerce_test`, so it doesn't touch your dev data. Create it once locally with:
> ```bash
> docker exec -it ecommerce-api-db-1 psql -U ecom -d ecommerce -c "CREATE DATABASE ecommerce_test;"
> ```
> In CI, this database is created automatically by the GitHub Actions Postgres service container — no manual step needed there.

**Current status:** 4/4 unit tests passing, 5/5 integration tests passing.

---

## Docker Command Reference

Commands used throughout development and debugging — handy for anyone picking up this repo.

```bash
# Start everything in the background
docker compose up -d

# Start just the database
docker compose up -d db

# Rebuild after changing requirements.txt (use --no-cache if a dependency change isn't picking up)
docker compose build --no-cache api
docker compose up -d api

# View running containers
docker ps

# Tail logs for the API service
docker logs ecommerce-api-api-1 --tail 50

# Restart just the API without rebuilding
docker compose restart api

# Open a SQL shell directly inside the Postgres container (no pgAdmin needed)
docker exec -it ecommerce-api-db-1 psql -U ecom -d ecommerce

# Run a one-off SQL command without opening an interactive shell
docker exec -it ecommerce-api-db-1 psql -U ecom -d ecommerce -c "SELECT id, email, is_admin FROM users;"

# Stop all services
docker compose down

# Stop and wipe the database volume (full reset — you will lose all data)
docker compose down -v
```

---

## Troubleshooting

**`role "postgres" does not exist` / `role "user" does not exist` when connecting via psql**
Your actual database user is defined in `docker-compose.yml` under the `db` service's `POSTGRES_USER`, not in `.env` (which is unused by Docker). Check `docker-compose.yml` for the real username before connecting.

**`ValueError: password cannot be longer than 72 bytes` on registration**
This is a known compatibility issue between `passlib` and `bcrypt` 4.x, not an actual password-length problem. Fix by pinning `bcrypt==4.0.1` in `requirements.txt`, then rebuild with `docker compose build --no-cache api`.

**A request to `/products` (no trailing slash) hangs with no response**
The route is registered as `/products/` with a trailing slash. Some clients silently hang on the redirect. Always include the trailing slash.

**`asyncpg.exceptions.InvalidCatalogNameError: database "ecommerce_test" does not exist`**
The integration test database doesn't exist locally yet (it's auto-created in CI, but not on your machine). Create it once: see [Running Tests](#running-tests).

**`ScopeMismatch` error when running integration tests**
Caused by a session-scoped fixture depending on pytest-asyncio's function-scoped `event_loop`. Fixed by defining a session-scoped `event_loop` fixture in `tests/conftest.py`.

---

## Project Structure

```
ecommerce-api/
├── app/
│   ├── api/v1/endpoints/     # Route handlers: auth, users, products, orders
│   ├── core/                 # Config (Pydantic Settings), JWT security, logging
│   ├── db/                   # Async SQLAlchemy engine, session, Redis cache
│   ├── models/                # ORM models: User, Product, Order, OrderItem
│   ├── schemas/               # Pydantic request/response schemas
│   ├── services/               # Business logic layer
│   └── main.py                 # App entry point, middleware, lifespan
├── tests/
│   ├── conftest.py             # Shared fixtures (session-scoped event loop)
│   ├── unit/                   # Fast isolated service tests (mocked, no DB)
│   └── integration/            # Full HTTP tests against a real test database
├── .github/workflows/ci.yml    # GitHub Actions CI pipeline
├── .env.example                # Environment variable template (for local, non-Docker runs)
├── alembic.ini                 # Database migration config
├── docker-compose.yml          # Local dev: API + PostgreSQL + Redis
├── Dockerfile                   # Container image definition
└── requirements.txt              # Python dependencies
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
