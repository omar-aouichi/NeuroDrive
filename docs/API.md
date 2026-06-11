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
  "phone": "+212600000002",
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
    "phone": "+212600000002",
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
  "currency": "MAD",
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

The booking service validates availability, applies insurance/delivery pricing, creates a separate security-deposit authorization, generates a rental contract, and keeps the car unavailable through active pickup/return/admin-review states.

| Method | Path | Auth | Description |
| --- | --- | --- | --- |
| POST | `/bookings` | Renter | Create a booking with optional insurance and delivery details. |
| GET | `/bookings` | User | Renters see their trips; owners see bookings for their fleet. |
| PATCH | `/bookings/{id}/cancel` | Booking renter or owner | Cancel before active trip/return states. |
| PATCH | `/bookings/{id}/owner-ready` | Owner | Confirm the car is ready for pickup. |
| PATCH | `/bookings/{id}/pickup/start` | Renter | Start pickup inspection. |
| POST | `/bookings/{id}/pickup/inspection` | Renter | Submit before-pickup photos, fuel, mileage, checklist, and signature. Trip starts only after this step. |
| PATCH | `/bookings/{id}/return/start` | Renter/owner | Start return inspection. |
| POST | `/bookings/{id}/return/inspection` | Renter/owner | Submit after-return inspection, compare before/after photos, calculate fuel/mileage/late/damage/cleaning fees, and route problems to admin review. |
| GET | `/bookings/{id}/inspections` | Participant/admin | List pickup and return inspections. |
| GET | `/bookings/{id}/contract` | Participant/admin | Return generated rental contract metadata/PDF URL. |

### Create Booking Request

```json
{
  "car_id": 1,
  "start_date": "2026-06-12",
  "end_date": "2026-06-15",
  "insurance_product_id": 2,
  "cancellation_policy_type": "moderate",
  "pickup_location_type": "delivery",
  "delivery_address": "Tangier Ibn Battouta Airport",
  "delivery_distance_km": 8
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
| POST | `/enterprise/admin/insurance-products` | Configure basic, premium, and full-protection insurance options. |
| GET/POST | `/enterprise/admin/impersonation` | Super-admin read-only view-as sessions with audit logging. |
| PATCH | `/enterprise/admin/impersonation/{id}/end` | End an impersonation session. |
| GET/POST | `/enterprise/admin/blacklist` | Block license plates, VINs, phones, emails, and payment card fingerprints. |
| GET/POST | `/enterprise/admin/reason-codes` | Required admin reason codes for audit-sensitive decisions. |
| GET/POST | `/enterprise/admin/export-reports` | Ready CSV/PDF exports for bookings, payments, taxes, users, vehicles, claims, reviews, and earnings. |
| GET/POST | `/enterprise/admin/webhooks` | Webhook endpoint management for booking, payment, vehicle, user, dispute, and payout events. |
| POST | `/enterprise/admin/webhooks/{id}/test` | Queue a test webhook delivery. |
| GET | `/enterprise/admin/webhook-deliveries` | Webhook delivery log. |
| POST | `/enterprise/admin/availability-conflicts/scan` | Scan double bookings, maintenance visibility, expired documents, blocked owners, and open claims. |
| GET | `/enterprise/admin/availability-conflicts` | Availability conflict queue. |
| GET | `/enterprise/admin/activity-heatmap` | City demand, booking, cancellation, fraud, supply, and search heatmap. |
| POST | `/enterprise/admin/demand-signals` | Add seasonal demand signals for owner pricing calendars. |
| GET | `/enterprise/admin/moderation-queue` | Unified queues for vehicles, KYC, reviews, damage claims, refunds, suspicious payments, expired documents, and support escalations. |
| GET | `/enterprise/admin/financial-control` | Commission, payout, refund, deposit, tax, city, and category financial controls. |
| GET | `/enterprise/admin/security-events` | Rate-limit, suspicious IP, fake-account, failed-payment, and device-fingerprint alerts. |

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
| GET | `/enterprise/owner/advanced-analytics` | Monthly earnings, top vehicles, occupancy, cancellations, ratings, revenue by city/category, maintenance cost, net profit, upcoming bookings, renewals, and low performers. |
| GET/POST | `/enterprise/owner/maintenance` | Oil, tire, insurance, inspection, registration, reminder, cost, history, and unavailable-during-maintenance records. |
| GET/POST | `/enterprise/owner/extras` | Owner extras such as child seats, GPS, Wi-Fi, extra drivers, delivery, cleaning, and fuel packages. |
| GET | `/enterprise/owner/demand-calendar` | Seasonal demand calendar by city. |
| GET/POST | `/enterprise/owner/pricing-recommendations` | Smart pricing recommendations and generated owner advice. |
| GET | `/enterprise/owner/quality-metrics` | Response time, approval time, cancellations, acceptance, completed trips, and dispute rate. |
| GET | `/enterprise/owner/verification-profile` | Owner level: new, verified, trusted, premium, or fleet partner. |
| GET/POST | `/enterprise/fleet-companies` | Fleet company profile, tax/license data, branches, and pickup offices. |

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
| PATCH | `/enterprise/notifications/{id}/read` | Mark a notification as read. |
| GET | `/enterprise/insurance-products` | Active insurance options for checkout. |
| GET | `/enterprise/cancellation-policies` | Active flexible, moderate, strict, and non-refundable cancellation rules. |
| POST | `/enterprise/bookings/{id}/no-show` | Mark no-show, apply fee, release availability, notify owner, and queue admin review. |
| GET | `/enterprise/bookings/no-shows` | No-show records for renter, owner, or admin. |
| PATCH | `/enterprise/bookings/{id}/late-return/automation` | Detect late return, calculate hourly fee, notify parties, and block renter until resolved. |
| GET | `/enterprise/bookings/{id}/timeline` | Booking lifecycle timeline from creation through deposit release. |
| GET | `/enterprise/deposits` | Deposit authorization/hold/release/charge records for current user/admin. |
| GET | `/enterprise/deposits/{id}/transactions` | Deposit transaction history. |
| GET/POST | `/enterprise/damage-claims` | Damage claim list and owner claim creation linked to a booking. |
| PATCH | `/enterprise/damage-claims/{id}/respond` | Renter response to owner proof. |
| GET | `/enterprise/vehicles/{car_id}/damage-history` | Damage history for a vehicle. |
| PATCH | `/enterprise/contracts/{id}/sign` | Store renter/owner digital signatures. |
| GET/POST | `/enterprise/bookings/{id}/extras` | Add/list selected booking extras. |
| GET/POST | `/enterprise/bookings/{id}/extra-drivers` | Add/list extra drivers with license, KYC, owner approval, and insurance validation. |
| PATCH | `/enterprise/extra-drivers/{id}/decision` | Owner/admin extra-driver decision. |
| GET/POST | `/enterprise/business/accounts` | Business rental accounts with employees, invoices, tax info, approval, and discounts. |
| GET/POST | `/enterprise/long-term-rentals` | Weekly/monthly rental requests with deposits, renewals, contracts, and maintenance intervals. |
| PATCH | `/enterprise/long-term-rentals/{id}/renew` | Request long-term rental renewal. |
| GET/POST | `/enterprise/marketplace/favorites` | Favorite cars. |
| GET/POST | `/enterprise/marketplace/saved-searches` | Saved filters with availability/price-drop notifications. |
| GET/POST | `/enterprise/marketplace/recently-viewed` | Recently viewed cars. |
| GET | `/enterprise/marketplace/compare` | Vehicle comparison by price, rating, fuel, seats, insurance, deposit, mileage limit, delivery, cancellation, and owner rating. |
| GET/POST | `/enterprise/marketplace/search-alerts` | Email/push alerts for availability and price drops. |
| GET | `/enterprise/marketplace/ranked-cars` | Ranked cars by availability, price competitiveness, rating, response time, cancellation rate, verification, conversion, and preference. |
| GET | `/enterprise/marketplace/extras` | Public extra services for a car or owner inventory. |
| GET | `/enterprise/owners/{id}/public-profile` | Public owner rating, cars, rentals, response time, badge, reviews, cancellation rate, and joined date. |
| GET | `/enterprise/renters/me/trust-badge` | Renter trust level based on trips, documents, claims, late returns, and payment issues. |
| GET/POST | `/enterprise/mobile/devices` | Device tokens, push settings, platform, device name, and app version. |
| POST | `/enterprise/mobile/sessions` | Mobile/API session tracking with API version defaults. |
| GET | `/enterprise/localization/bundle` | MAD, Moroccan cities/airports/train stations, English/French/Arabic, RTL Arabic, and invoice labels. |
| GET/POST | `/enterprise/conversations` | Conversation list and creation. |
| GET/POST | `/enterprise/conversations/{conversation_id}/messages` | Chat messages. |
| GET/POST | `/enterprise/bookings/{id}/handover-qr` | Owner-generated QR handover and renter scan start pickup. |
| GET/POST | `/enterprise/bookings/{id}/contract-versions` | Contract version history with PDF snapshots, signatures, timestamps, and IP address. |
| POST | `/enterprise/owner/vehicles/{id}/identity-check` | VIN/license-plate duplicate checks and admin warnings. |
| GET | `/enterprise/owner/vehicles/{id}/plate-history` | License plate history. |
| POST | `/enterprise/bookings/{id}/cancellation-records` | Owner/renter cancellation reason, refund, penalty, coupon, and risk/ranking effects. |
| GET/POST | `/enterprise/bookings/{id}/extensions` | Trip extension requests, owner decisions, extra price, payment flag, and contract update. |
| POST | `/enterprise/bookings/{id}/emergency` | Active-trip emergency case, owner/admin notification, support ticket, location, and instructions. |
| GET/POST | `/enterprise/bookings/{id}/lost-items` | Lost/found item reporting, matching, returned/closed status, and delivery fee. |
| GET/POST | `/enterprise/bookings/{id}/replacement-offers` | Replacement vehicle offers, renter/admin decisions, price difference, and refunds. |
| GET | `/enterprise/vehicles/{id}/similar` | Similar-car fallback by city, price, category, transmission, seats, and availability. |
| POST | `/enterprise/reviews/{id}/report` | Anti-fake-review reporting and moderation queue entry. |
| GET | `/enterprise/bookings/{id}/price-breakdown` | Transparent pay-now/deposit breakdown. |
| GET/POST | `/enterprise/owner/vehicles/{id}/calendar-sync` | iCal/Google calendar export/import sync records. |
| GET | `/enterprise/owner/vehicles/{id}/checklist` | Owner assistant checklist for photos, documents, availability, location, pricing, policy, and approval. |
| GET | `/enterprise/admin/vehicles/{id}/quality-score` | Listing quality score for ranking/admin review. |
| GET/POST | `/enterprise/admin/eligibility-rules` | Car/category eligibility rules and higher-deposit rules. |
| GET | `/enterprise/vehicles/{id}/deposit-quote` | Dynamic deposit quote by value, duration, risk, insurance/category, and rules. |
| GET/POST | `/enterprise/owner/payouts` | Delayed owner payout history with dispute/damage holds. |
| GET | `/enterprise/admin/platform-health` | API, DB, payment, queue, email/SMS, failed jobs, slow endpoints, and error-rate health. |
| GET/POST | `/enterprise/admin/feature-flags` | Feature flag controls. |
| GET/POST | `/enterprise/legal/terms-acceptance` | Terms version acceptance and re-acceptance tracking. |
| GET/POST | `/enterprise/privacy/requests` | Data download/delete/payment-method/document/privacy requests. |
| GET/PATCH | `/enterprise/privacy/preferences` | Notification and privacy settings. |
| GET/POST | `/enterprise/admin/simulations` | Business simulation scenarios and projected results. |
| GET/POST | `/enterprise/seo-pages` | Public SEO landing pages for city/category/airport rental searches. |


### Safety, AI, and Incident Operations

| Method | Path | Description |
| --- | --- | --- |
| GET/POST | `/enterprise/bookings/{id}/damage-comparison` | AI-assisted before/after photo comparison with scratch/dent findings, owner confirmation, renter dispute, and admin side-by-side review. |
| GET | `/enterprise/admin/damage-comparisons` | Damage photo comparison queue for admin/owner/renter context. |
| PATCH | `/enterprise/admin/damage-comparisons/{id}/decision` | Admin decision for AI damage comparisons. |
| POST | `/enterprise/admin/documents/{document_id}/ocr` | OCR extraction for ID/license documents with blur, fake/reused flags, expiration extraction, and admin-review routing. |
| GET | `/enterprise/admin/document-ocr` | OCR verification log. |
| GET/PATCH | `/enterprise/bookings/{id}/key-handover` | Owner key handover, renter receipt, key return, lost-key fee, spare key status, and dispute routing. |
| GET | `/enterprise/admin/key-handovers` | Key handover records across bookings. |
| POST | `/enterprise/bookings/{id}/cleanliness-score` | Interior/exterior cleanliness score, smoke/trash report, owner proof, and cleaning-fee request. |
| GET | `/enterprise/admin/cleanliness-scores` | Cleanliness score review list. |
| GET/PUT | `/enterprise/owner/vehicles/{id}/policy` | Smoking/pet policy, penalties, and return-cleanliness notes. |
| GET | `/enterprise/owner/vehicle-policies` | Owner/admin vehicle policy list. |
| POST | `/enterprise/bookings/{id}/policy-violations` | Smoking, pet, cleaning, unsafe vehicle, and other violation reports with evidence. |
| GET | `/enterprise/policy-violations` | Policy violation list for renter, owner, or admin. |
| PATCH | `/enterprise/admin/policy-violations/{id}/decision` | Admin policy-violation decision and approved fee charging. |
| POST | `/enterprise/bookings/{id}/traffic-fines` | Speed, parking, toll, red-light, and other fine reports linked to a booking. |
| GET | `/enterprise/traffic-fines` | Traffic fine list by current role. |
| PATCH | `/enterprise/admin/traffic-fines/{id}/decision` | Verify, dispute, charge, or mark traffic fine paid. |
| POST | `/enterprise/bookings/{id}/toll-fees` | Toll/highway fee proof linked to a booking. |
| GET | `/enterprise/toll-fees` | Toll fee list by current role. |
| PATCH | `/enterprise/admin/toll-fees/{id}/decision` | Toll fee admin decision and renter charge state. |
| POST | `/enterprise/bookings/{id}/accident-report` | Accident report with photos, police/insurance reports, emergency contact, insurance claim ID, and automatic vehicle unavailability. |
| GET | `/enterprise/accident-reports` | Accident reports for renter, owner, or admin. |
| POST | `/enterprise/admin/vehicles/{car_id}/immobilization` | Set vehicle immobilization state: maintenance, accident, insurance claim, expired documents, admin suspension, owner pause, or inspection. |
| GET/PATCH | `/enterprise/admin/immobilizations` | List immobilizations and resolve a record. |
| GET/POST | `/enterprise/admin/fraud-rules` | No-code fraud rules with condition JSON and actions such as block, manual review, flag user/owner, or increase deposit. |
| POST | `/enterprise/admin/fraud-rules/evaluate` | Evaluate booking/user context against active fraud rules. |
| GET/POST | `/enterprise/admin/notes` | Private admin notes on users, vehicles, bookings, payments, disputes, and claims. |
| POST | `/enterprise/user-reports` | User reports for fake owners/cars, bad behavior, harassment, unsafe vehicles, payment problems, or review abuse. |
| PATCH | `/enterprise/admin/user-reports/{id}` | Admin investigation status and notes for user reports. |
| GET/PUT | `/enterprise/owner/vehicles/{id}/safety-checklist` | Brakes, lights, tires, belts, AC, warning lights, spare tire, documents, and insurance checklist. |
| GET | `/enterprise/admin/safety-checklists` | Safety checklist queue. |
| GET | `/enterprise/bookings/{id}/risk-assessment` | Booking risk label based on renter history, car value, trip duration, location/payment/KYC/dispute factors. |
| GET | `/enterprise/admin/booking-risk-assessments` | Admin booking risk-label list. |
| POST | `/enterprise/admin/education` | Admin owner/renter education article management. |
| GET | `/enterprise/education/{owner|renter}` | Owner education center and renter safety guide articles. |
| GET/POST | `/enterprise/admin/announcements` | Admin announcements targeted to all users, owners, renters, or a city. |
| GET | `/enterprise/announcements` | Current user active announcements. |
| GET/POST | `/enterprise/admin/commission-experiments` | Commission experiments by city, category, or owner segment. |
| GET/POST | `/enterprise/owner/import-jobs` | CSV/Excel-style fleet import jobs with bulk photo/pricing/availability/document results. |
| GET/POST | `/enterprise/admin/backups` | Database backup panel with health, size, URL, scheduled/manual status. |
| PATCH | `/enterprise/admin/backups/{id}/restore` | Mark a backup restore event. |

### AI

| Method | Path | Description |
| --- | --- | --- |
| GET | `/enterprise/ai/recommendations` | AI-ranked vehicle recommendations. |
| GET | `/enterprise/ai/pricing/{car_id}` | AI pricing suggestion for an owner/admin vehicle. |
