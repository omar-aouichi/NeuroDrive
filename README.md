# NeuroDrive AI Car Rental Marketplace

NeuroDrive is a full-stack, AI-inspired car rental marketplace. Owners register, submit legal certification, and publish verified fleet inventory with location, pricing, availability, and vehicle metadata. Renters search live availability, reserve cars, complete secure checkout, manage trips, and leave reviews.

## Stack

- **Backend:** FastAPI, SQLAlchemy 2, PostgreSQL, JWT auth, optional Stripe PaymentIntents, enterprise compliance/risk/support APIs
- **Frontend:** React + Vite, responsive AI-themed UI, generated local hero asset, lucide icons, Framer Motion dashboard surfaces
- **Infrastructure:** Docker Compose with PostgreSQL by default, optional Redis/RabbitMQ/Celery/Elasticsearch/MinIO/Prometheus/Grafana/Loki profile
- **Docs:** API, component, and deployment docs in `docs/`

## Project Layout

```text
backend/
  app/
    core/              Settings, database, security
    routers/           Auth, certifications, cars, bookings, payments, reviews
    services/          Availability, booking, and payment domain logic
    models.py          SQLAlchemy tables and enums
    schemas.py         Pydantic request/response contracts
    seed.py            Demo data and admin seeding
frontend/
  src/
    api/               API client
    assets/            Project-local generated visual asset
    components/        Marketplace UI components
    context/           Auth context
    data/              Demo fallback inventory
    App.jsx            Application shell and workflow orchestration
docs/                  Endpoint, component, and deployment references
```

## Quick Start With Docker

1. Create an environment file:

```bash
cp .env.example .env
```

2. Start the stack:

```bash
docker compose up --build
```

If Docker requires elevated permissions on your machine, use the same prefix for every command, for example `sudo docker compose up --build` and `sudo docker compose exec backend python -m app.seed`.

The PostgreSQL service is intentionally not published on host port `5432`; the backend reaches it through Docker's internal network, which avoids conflicts with a local PostgreSQL installation. The backend is published on host port `8001` by default to avoid common local API conflicts; change `BACKEND_PORT` in `.env` if needed.

3. Open the app:

- Frontend: http://localhost:5173
- API docs: http://localhost:8001/api/docs
- Health check: http://localhost:8001/api/health

4. Seed demo users and verified owner inventory after the stack is running:

```bash
docker compose exec backend python -m app.seed
```

If a previous startup failed, clean up the partially created containers first:

```bash
docker compose down
docker compose up --build
```

If port `8001` is also in use, set another host port in `.env`, for example `BACKEND_PORT=8002`, then run `docker compose down` and start again.

Demo credentials after seeding:

- Owner: `owner@neurodrive.local` / `OwnerPass123!`
- Renter: `renter@neurodrive.local` / `RenterPass123!`
- Admin: `admin@neurodrive.local` / value of `SEED_ADMIN_PASSWORD`

## Large Marketplace Data

The seed command now creates a populated marketplace: 10 verified owners, 8 renters, 48 cars, 12 Moroccan city markets, vehicle profiles, reviews, completed bookings, coupons, KYC records, wallets, and support tickets.

Run this after rebuilding or whenever you want to populate a fresh database:

```bash
sudo docker compose exec backend python -m app.seed
```

If your database was created before the enterprise tables were added, restart the backend first so SQLAlchemy creates the new tables:

```bash
sudo docker compose down
sudo docker compose up -d --build
sudo docker compose exec backend python -m app.seed
```

To completely reset local data and rebuild the larger dataset from scratch:

```bash
sudo docker compose down -v
sudo docker compose up -d --build
sudo docker compose exec backend python -m app.seed
```

## Troubleshooting

### Bcrypt error while seeding

If `python -m app.seed` reports `error reading bcrypt version` or `password cannot be longer than 72 bytes`, rebuild the backend image so Docker installs the pinned Passlib-compatible bcrypt package:

```bash
sudo docker compose down
sudo docker compose build --no-cache backend
sudo docker compose up -d --build
sudo docker compose exec backend python -m app.seed
```

### PostgreSQL orphan type while seeding

If seeding reports `duplicate key value violates unique constraint` with `pg_type_typname_nsp_index` for a table name like `users`, rebuild the backend so the schema repair helper runs before table creation:

```bash
sudo docker compose down
sudo docker compose up -d --build
sudo docker compose exec backend python -m app.seed
```

If the local database is only development data and still fails, reset the Docker volume with `sudo docker compose down -v`, then start and seed again.

## Local Development Without Docker

Backend:

```bash
cd backend
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
export DATABASE_URL="postgresql+psycopg://neurodrive:neurodrive@localhost:5432/neurodrive"
uvicorn app.main:app --reload
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

## Enterprise Expansion

The platform now includes additive enterprise domains for:

- Super admin dashboards, audit logs, fraud signals, coupons, commissions, KYC, and vehicle approvals.
- Owner vehicle operations, dynamic pricing rules, analytics, documents, and support workflows.
- Renter wallet, rewards, KYC, AI recommendations, support tickets, and disputes.
- Optional worker/search/object-storage/observability services through `docker compose --profile platform up -d --build`.

## Payment Modes

- If `STRIPE_SECRET_KEY` is set, `/api/payments/checkout` creates a Stripe PaymentIntent and returns the client secret.
- If Stripe is not configured, the backend uses `development_mock`, marks the payment as paid, and confirms the booking for local demos only.
- Stripe webhook handling is available at `/api/payments/stripe/webhook` when `STRIPE_WEBHOOK_SECRET` is configured.

## Documentation

- [API endpoints](docs/API.md)
- [Frontend components](docs/COMPONENTS.md)
- [Deployment steps](docs/DEPLOYMENT.md)
- [Architecture](docs/ARCHITECTURE.md)
- [ER diagram](docs/ERD.md)
- [Security guide](docs/SECURITY.md)
- [Operations guide](docs/OPERATIONS.md)
- [Admin guide](docs/ADMIN_GUIDE.md)
- [Owner guide](docs/OWNER_GUIDE.md)
- [Renter guide](docs/RENTER_GUIDE.md)
- [Testing strategy](docs/TESTING.md)
