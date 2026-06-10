# ER Diagram

```mermaid
erDiagram
  users ||--o{ cars : owns
  users ||--o{ bookings : rents
  users ||--o{ reviews : writes
  users ||--o| user_trust_profiles : has
  users ||--o{ kyc_cases : submits
  users ||--o{ verification_documents : uploads
  users ||--o| wallets : owns
  cars ||--o{ bookings : receives
  cars ||--o{ reviews : receives
  cars ||--o| vehicle_operational_profiles : extends
  cars ||--o{ availability_blocks : blocks
  cars ||--o{ dynamic_pricing_rules : prices
  bookings ||--o| payments : paid_by
  bookings ||--o| reviews : closes_with
  bookings ||--o{ disputes : may_have
  users ||--o{ support_tickets : opens
  users ||--o{ notifications : receives
  users ||--o{ audit_logs : acts
  users ||--o{ fraud_signals : may_have
  conversations ||--o{ chat_messages : contains
  wallets ||--o{ wallet_transactions : records
```
