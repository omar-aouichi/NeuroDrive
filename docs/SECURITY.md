# Security Guide

Implemented foundations:

- JWT bearer authentication.
- Role checks for renter, owner, admin, and super admin APIs.
- Password hashing via Passlib bcrypt with a pinned compatible bcrypt package.
- Owner certification gate before car listing.
- KYC, document verification, trust profiles, audit logs, fraud signals, and account states.
- Local-only database/tooling ports in Compose.

Production hardening checklist:

- Replace `JWT_SECRET` and all default credentials.
- Add refresh-token rotation and token revocation storage.
- Add OAuth providers, 2FA, recovery codes, and verified device tables.
- Put the API behind TLS and a WAF/reverse proxy.
- Add rate limiting and CAPTCHA on public auth endpoints.
- Store documents in private object storage with signed URLs.
- Add Alembic migrations before production schema changes.
- Enable Sentry/OpenTelemetry export and alerting.
