# Testing Strategy

Current tests:

- FastAPI health endpoint.
- OpenAPI availability.

Target production test suite:

- Unit tests for pricing, fraud scoring, booking overlap detection, and wallet accounting.
- Integration tests for auth, KYC, vehicle approval, booking, payment, refund, disputes, and reviews.
- End-to-end Playwright tests for renter, owner, and admin workflows.
- Load tests for search, booking creation, and checkout.
- Security tests for auth rate limits, authorization bypass, upload validation, and injection surfaces.

Run backend checks:

```bash
cd backend
pytest
```
