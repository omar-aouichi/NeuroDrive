# API Reference

Base URL: `http://localhost:8000/api`

Interactive OpenAPI docs are available at `/api/docs` and ReDoc at `/api/redoc`.

## Authentication

Most write endpoints require a bearer token:

```http
Authorization: Bearer <access_token>
```

Tokens are returned by `POST /auth/register` and `POST /auth/login`.

Public roles are `owner` and `renter`. `admin` users are created through `python -m app.seed` and are used to approve or reject owner certifications.

## System

| Method | Path | Auth | Description |
| --- | --- | --- | --- |
| GET | `/health` | Public | Service health check. |

## Auth and Profiles

| Method | Path | Auth | Description |
| --- | --- | --- | --- |
| POST | `/auth/register` | Public | Register an owner or renter and return a JWT. |
| POST | `/auth/login` | Public | Authenticate and return a JWT. |
| GET | `/auth/me` | User | Return the current profile. |
| PATCH | `/auth/me` | User | Update profile fields: `full_name`, `phone`, `avatar_url`, `bio`. |

### Register Request

```json
{
  "email": "renter@example.com",
  "password": "StrongPass123!",
  "full_name": "Renter Name",
  "phone": "+15551234567",
  "role": "renter"
}
```

### Auth Response

```json
{
  "access_token": "jwt-token",
  "token_type": "bearer",
  "user": {
    "id": 1,
    "email": "renter@example.com",
    "full_name": "Renter Name",
    "phone": "+15551234567",
    "role": "renter",
    "avatar_url": null,
    "bio": null,
    "created_at": "2026-06-10T12:00:00"
  }
}
```

## Legal Certifications

Owners must have a certification with status `verified` before the API allows car publishing.

| Method | Path | Auth | Description |
| --- | --- | --- | --- |
| POST | `/certifications` | Owner | Submit or replace legal certification metadata and optional PDF/PNG/JPG file. |
| GET | `/certifications/me` | Owner | Return the owner certification record, or `null`. |
| PATCH | `/certifications/{id}/decision` | Admin | Set a certification to `verified` or `rejected`. |

### Submit Certification

`POST /certifications` uses `multipart/form-data`:

| Field | Required | Notes |
| --- | --- | --- |
| `document_name` | Yes | Legal document display name. |
| `issuing_authority` | Yes | Authority that issued the document. |
| `certificate_number` | Yes | License/certificate number. |
| `file` | No | PDF, PNG, or JPG. Stored under `/uploads/certifications`. |

### Admin Decision

```json
{
  "status": "verified",
  "rejection_reason": null
}
```

## Cars and Search

Only cars owned by verified owners are returned in public search.

| Method | Path | Auth | Description |
| --- | --- | --- | --- |
| GET | `/cars` | Public | Search active cars by location, availability, EV flag, and price. |
| GET | `/cars/{id}` | Public | Get one active car. |
| GET | `/cars/mine` | Owner | List the current owner's cars. |
| POST | `/cars` | Verified owner | Publish a car. |
| PATCH | `/cars/{id}` | Verified owner | Update an owned car. |
| DELETE | `/cars/{id}` | Owner | Deactivate an owned car. |

### Search Query Params

| Param | Type | Description |
| --- | --- | --- |
| `location` | string | Matches city, country, or pickup address. |
| `available_from` | date | Start date; must be paired with `available_to`. |
| `available_to` | date | End date; must follow `available_from`. |
| `electric` | boolean | `true` for EV-only search. |
| `min_price_cents` | integer | Minimum daily rate in cents. |
| `max_price_cents` | integer | Maximum daily rate in cents. |

### Create Car Request

```json
{
  "make": "Tesla",
  "model": "Model 3 Long Range",
  "year": 2025,
  "category": "electric sedan",
  "location_city": "Casablanca",
  "location_country": "Morocco",
  "pickup_address": "Casa Voyageurs Mobility Hub",
  "latitude": 33.5899,
  "longitude": -7.6039,
  "daily_rate_cents": 8900,
  "currency": "USD",
  "seats": 5,
  "transmission": "automatic",
  "electric": true,
  "autonomy_score": 96,
  "image_url": "https://example.com/car.jpg",
  "description": "Long-range EV with premium cabin.",
  "availability_start": "2026-06-11",
  "availability_end": "2026-07-20"
}
```

## Bookings

The booking service validates that requested dates sit inside the car availability window and do not overlap pending or confirmed bookings.

| Method | Path | Auth | Description |
| --- | --- | --- | --- |
| POST | `/bookings` | Renter | Create a pending booking. |
| GET | `/bookings` | User | Renters see their trips; owners see bookings for their fleet. |
| PATCH | `/bookings/{id}/cancel` | Booking renter or owner | Cancel a pending or confirmed booking. |

### Create Booking Request

```json
{
  "car_id": 1,
  "start_date": "2026-06-12",
  "end_date": "2026-06-15"
}
```

## Payments

| Method | Path | Auth | Description |
| --- | --- | --- | --- |
| POST | `/payments/checkout` | Renter | Create or return a payment for a booking. |
| POST | `/payments/stripe/webhook` | Stripe signature | Confirm bookings from Stripe `payment_intent.succeeded`. |

### Checkout Request

```json
{
  "booking_id": 1
}
```

When Stripe is configured, response status is typically `requires_action` and includes `provider_client_secret`. When Stripe is not configured, the response provider is `development_mock`, status is `paid`, and the booking is confirmed immediately.

## Reviews

| Method | Path | Auth | Description |
| --- | --- | --- | --- |
| GET | `/reviews/cars/{car_id}` | Public | List reviews for a car. |
| POST | `/reviews` | Renter | Review a confirmed or completed booking. |

### Create Review Request

```json
{
  "booking_id": 1,
  "rating": 5,
  "comment": "Fast pickup, clean car, and accurate availability."
}
```

## Key Error Codes

| Code | Meaning |
| --- | --- |
| `400` | Invalid input, date range, upload type, or admin decision. |
| `401` | Missing or invalid bearer token. |
| `403` | Role or ownership requirement failed. |
| `404` | Requested resource was not found. |
| `409` | Business rule conflict, such as overlapping dates or duplicate email. |
| `503` | Stripe webhook endpoint is called without Stripe webhook configuration. |


## Enterprise APIs

All enterprise endpoints are prefixed with `/enterprise`.

### Admin and Super Admin

| Method | Path | Description |
| --- | --- | --- |
| GET | `/enterprise/admin/dashboard` | Platform metrics for users, vehicles, revenue, disputes, fraud, KYC, and approvals. |
| GET | `/enterprise/admin/analytics` | Status distributions for revenue, roles, bookings, vehicles, and risk. |
| GET | `/enterprise/admin/users` | Recent users for management dashboards. |
| PATCH | `/enterprise/admin/users/{user_id}/trust` | Suspend/ban/activate users and update trust signals. |
| GET | `/enterprise/admin/kyc` | KYC review queue. |
| PATCH | `/enterprise/admin/kyc/{case_id}/decision` | Approve or reject KYC. |
| PATCH | `/enterprise/admin/documents/{document_id}/decision` | Approve, reject, or expire verification documents. |
| GET | `/enterprise/admin/vehicles/pending` | Vehicle approval queue. |
| PATCH | `/enterprise/admin/vehicles/{car_id}/decision` | Approve, reject, suspend, or activate a vehicle. |
| GET/POST | `/enterprise/admin/fraud` | Review or create fraud signals. |
| GET | `/enterprise/admin/audit-logs` | Audit trail. |
| GET/POST | `/enterprise/admin/coupons` | Coupon management. |
| GET/POST | `/enterprise/admin/commission-rules` | Commission management. |

### Compliance

| Method | Path | Description |
| --- | --- | --- |
| POST | `/enterprise/compliance/kyc` | Submit a KYC case. |
| GET | `/enterprise/compliance/kyc/me` | List current user's KYC cases. |
| POST | `/enterprise/compliance/documents` | Submit identity, license, business, vehicle, insurance, or tax documents. |
| GET | `/enterprise/compliance/documents` | List own documents, or all documents for admins. |

### Owner Operations

| Method | Path | Description |
| --- | --- | --- |
| PUT | `/enterprise/owner/vehicles/{car_id}/profile` | Add VIN, registration, insurance, features, media, rules, and operational settings. |
| GET | `/enterprise/owner/vehicles/{car_id}/profile` | Read enterprise vehicle profile. |
| GET/POST | `/enterprise/owner/pricing-rules` | Dynamic pricing rules. |
| GET | `/enterprise/owner/analytics` | Owner vehicle, booking, revenue, occupancy, rating, and support metrics. |

### Renter/Owner Shared Operations

| Method | Path | Description |
| --- | --- | --- |
| GET | `/enterprise/wallet/me` | Wallet and reward points. |
| GET | `/enterprise/wallet/me/transactions` | Wallet ledger. |
| GET/POST | `/enterprise/support/tickets` | Support ticket list and creation. |
| PATCH | `/enterprise/support/tickets/{ticket_id}` | Admin support ticket updates. |
| GET/POST | `/enterprise/disputes` | Dispute list and creation. |
| PATCH | `/enterprise/disputes/{dispute_id}` | Admin dispute decisions. |
| GET | `/enterprise/notifications` | Current user's notifications. |
| GET/POST | `/enterprise/conversations` | Conversation list and creation. |
| GET/POST | `/enterprise/conversations/{conversation_id}/messages` | Chat messages. |

### AI

| Method | Path | Description |
| --- | --- | --- |
| GET | `/enterprise/ai/recommendations` | AI-ranked vehicle recommendations. |
| GET | `/enterprise/ai/pricing/{car_id}` | AI pricing suggestion for an owner/admin vehicle. |
