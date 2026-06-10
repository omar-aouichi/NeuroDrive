# Deployment Guide

## Environment Variables

Create `.env` from `.env.example` and replace production secrets.

| Variable | Required | Description |
| --- | --- | --- |
| `DATABASE_URL` | Yes | PostgreSQL SQLAlchemy URL, for example `postgresql+psycopg://user:pass@host:5432/db`. |
| `JWT_SECRET` | Yes | Long random secret used to sign access tokens. Rotate if leaked. |
| `CORS_ORIGINS` | Yes | Comma-separated frontend origins allowed by the API. |
| `UPLOAD_DIR` | Yes | Directory for uploaded legal certification files. |
| `STRIPE_SECRET_KEY` | No | Enables real Stripe PaymentIntent creation. |
| `STRIPE_WEBHOOK_SECRET` | No | Required for signed Stripe webhook confirmation. |
| `VITE_API_URL` | Yes for frontend | Browser-visible API base URL, usually `https://api.example.com/api`. |

## Docker Compose Development

```bash
cp .env.example .env
docker compose up --build
```

The Compose database is not published to host port `5432`. The backend container listens on `8000`, but Compose publishes it to host port `8001` by default through `BACKEND_PORT`. The API uses `db:5432` inside Docker, and you can open a database shell with:

```bash
docker compose exec db psql -U neurodrive -d neurodrive
```

If Docker requires `sudo`, use `sudo` consistently for `up`, `down`, and `exec` commands. If a previous start failed, run `docker compose down` before starting again. If host port `8001` is already taken, set `BACKEND_PORT=8002` in `.env` and restart the stack.

Run the seed command once:

```bash
docker compose exec backend python -m app.seed
```

This creates demo owner, renter, admin, verified certification, and fleet inventory.

## Manual Backend Deployment

1. Provision PostgreSQL 15+ or 16+.
2. Set `DATABASE_URL` to a PostgreSQL URL using the `psycopg` driver.
3. Install dependencies:

```bash
cd backend
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
```

4. Start the API:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

5. Seed an admin user if needed:

```bash
python -m app.seed
```

The current app creates tables on startup with SQLAlchemy `create_all`. For a production team workflow, add Alembic migrations before introducing backwards-incompatible schema changes.

## Manual Frontend Deployment

1. Install dependencies:

```bash
cd frontend
npm install
```

2. Build with the production API URL:

```bash
VITE_API_URL=https://api.example.com/api npm run build
```

3. Deploy `frontend/dist` to a static host such as Nginx, Cloudflare Pages, Netlify, Vercel static output, or S3/CloudFront.

4. Configure the backend `CORS_ORIGINS` to include the deployed frontend origin.

## Stripe Production Setup

1. Set `STRIPE_SECRET_KEY` on the backend.
2. Create a Stripe webhook endpoint pointing to:

```text
https://api.example.com/api/payments/stripe/webhook
```

3. Subscribe to `payment_intent.succeeded`.
4. Set `STRIPE_WEBHOOK_SECRET` to the signing secret from Stripe.
5. In production, remove or disable reliance on the `development_mock` path by requiring Stripe keys in deployment configuration.

## Owner Certification Operations

1. Owners submit certification through the UI or `POST /api/certifications`.
2. Admin logs in and calls `PATCH /api/certifications/{id}/decision` with `verified` or `rejected`.
3. The API blocks `POST /api/cars` and `PATCH /api/cars/{id}` until the owner certification is verified.
4. Public search only returns cars belonging to verified owners.

## Storage Notes

Uploaded legal certification files are stored under `UPLOAD_DIR/certifications` and served from `/uploads`. In production, replace local mounted storage with durable object storage or a private document service if certificates contain sensitive data. If files remain local, restrict direct public access and serve them only through authenticated admin endpoints.

## Security Checklist

- Replace `JWT_SECRET` with a long random value.
- Serve API and frontend over HTTPS.
- Restrict `CORS_ORIGINS` to trusted domains.
- Configure Stripe keys and webhooks for real payments.
- Keep uploaded certification documents private in production.
- Use strong database credentials and private networking.
- Add rate limiting at the reverse proxy or API gateway.
- Add Alembic migrations before production schema evolution.

## Health and Smoke Tests

After deployment:

```bash
curl https://api.example.com/api/health
```

Then verify:

1. Register a renter.
2. Register an owner.
3. Submit owner certification.
4. Approve certification as admin.
5. Publish a car.
6. Search by city and dates.
7. Create booking as renter.
8. Complete payment.
9. Leave a review.
