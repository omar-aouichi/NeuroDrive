from datetime import datetime

import stripe
from fastapi import APIRouter, Depends, Header, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.deps import require_role
from app.models import BlacklistEntry, BlacklistSubjectType, Booking, Payment, User, UserRole
from app.schemas import PaymentCreate, PaymentRead
from app.services.payments import create_payment_for_booking, mark_payment_succeeded


router = APIRouter(prefix="/payments", tags=["payments"])


@router.post("/checkout", response_model=PaymentRead, status_code=status.HTTP_201_CREATED)
def create_checkout(
    payload: PaymentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.renter)),
) -> Payment:
    booking = db.get(Booking, payload.booking_id)
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    if payload.payment_card_fingerprint:
        normalized = "".join(payload.payment_card_fingerprint.strip().lower().split())
        entry = (
            db.query(BlacklistEntry)
            .filter(
                BlacklistEntry.subject_type == BlacklistSubjectType.payment_card,
                BlacklistEntry.normalized_value == normalized,
                BlacklistEntry.active.is_(True),
            )
            .first()
        )
        if entry and (not entry.expires_at or entry.expires_at > datetime.utcnow()):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Payment card is blocked on this platform")
    return create_payment_for_booking(db, booking, current_user)


@router.post("/stripe/webhook", status_code=status.HTTP_204_NO_CONTENT)
async def stripe_webhook(
    request: Request,
    stripe_signature: str | None = Header(default=None, alias="stripe-signature"),
    db: Session = Depends(get_db),
) -> None:
    settings = get_settings()
    if not settings.stripe_secret_key or not settings.stripe_webhook_secret:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Stripe webhook is not configured")

    payload = await request.body()
    try:
        event = stripe.Webhook.construct_event(payload, stripe_signature, settings.stripe_webhook_secret)
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid Stripe webhook") from exc

    if event["type"] == "payment_intent.succeeded":
        intent = event["data"]["object"]
        mark_payment_succeeded(db, intent["id"])
