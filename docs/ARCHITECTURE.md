# Architecture

NeuroDrive is organized as a modular marketplace platform. The current codebase keeps the core rental flow small and runnable while adding enterprise domains as additive tables and APIs.

## Layers

- API layer: FastAPI routers in `backend/app/routers`.
- Domain layer: SQLAlchemy models in `backend/app/models.py`.
- Service layer: booking, car availability, payment, and worker services in `backend/app/services` and `backend/app/worker.py`.
- Data layer: PostgreSQL for transactions, optional Redis for cache/results, RabbitMQ for jobs, Elasticsearch for search, and MinIO/S3 for documents/media.
- Frontend: React/Vite app with marketplace, owner, admin, support, wallet, and AI command surfaces.

## Enterprise Domains

- Identity and trust: `user_trust_profiles`, `kyc_cases`, `verification_documents`.
- Vehicle operations: `vehicle_operational_profiles`, `availability_blocks`, `dynamic_pricing_rules`.
- Payments and finance: `payments`, `wallets`, `wallet_transactions`, `commission_rules`, `coupons`.
- Customer operations: `support_tickets`, `disputes`, `conversations`, `chat_messages`, `notifications`.
- Risk and governance: `fraud_signals`, `audit_logs`.
- Platform catalog: `insurance_products`, `tax_rules`, `cms_pages`, `geo_markets`, `vehicle_categories`.

## Optional Platform Profile

Run core services:

```bash
docker compose up -d --build
```

Run the expanded platform dependencies:

```bash
docker compose --profile platform up -d --build
```
