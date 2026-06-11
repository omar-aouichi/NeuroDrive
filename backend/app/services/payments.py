from datetime import datetime

import stripe
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models import Booking, BookingStatus, DepositStatus, DepositTransaction, DepositTransactionKind, Payment, PaymentStatus, User


def activate_deposit_hold(db: Session, booking: Booking) -> None:
    deposit = booking.security_deposit
    if not deposit or deposit.status == DepositStatus.hold_active:
        return
    deposit.status = DepositStatus.hold_active
    deposit.held_at = datetime.utcnow()
    db.add(
        DepositTransaction(
            deposit_id=deposit.id,
            kind=DepositTransactionKind.hold,
            amount_cents=deposit.amount_cents,
            memo="Deposit hold activated after trip payment",
        )
    )


def create_payment_for_booking(db: Session, booking: Booking, renter: User) -> Payment:
    if booking.renter_id != renter.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Booking belongs to another renter")
    if booking.status == BookingStatus.cancelled:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Cancelled bookings cannot be paid")
    if booking.payment:
        return booking.payment

    settings = get_settings()
    payment = Payment(
        booking_id=booking.id,
        renter_id=renter.id,
        amount_cents=booking.total_cents,
        currency=booking.car.currency.lower(),
        provider="stripe" if settings.stripe_secret_key else "development_mock",
        status=PaymentStatus.pending,
    )

    if settings.stripe_secret_key:
        stripe.api_key = settings.stripe_secret_key
        intent = stripe.PaymentIntent.create(
            amount=booking.total_cents,
            currency=booking.car.currency.lower(),
            automatic_payment_methods={"enabled": True},
            metadata={"booking_id": str(booking.id), "renter_id": str(renter.id)},
        )
        payment.provider_payment_id = intent["id"]
        payment.provider_client_secret = intent["client_secret"]
        payment.status = PaymentStatus.requires_action
    else:
        payment.provider_payment_id = f"mock_{booking.id}"
        payment.status = PaymentStatus.paid
        payment.paid_at = datetime.utcnow()
        booking.status = BookingStatus.confirmed
        activate_deposit_hold(db, booking)

    db.add(payment)
    db.commit()
    db.refresh(payment)
    return payment


def mark_payment_succeeded(db: Session, provider_payment_id: str) -> Payment | None:
    payment = db.query(Payment).filter(Payment.provider_payment_id == provider_payment_id).first()
    if not payment:
        return None
    payment.status = PaymentStatus.paid
    payment.paid_at = datetime.utcnow()
    payment.booking.status = BookingStatus.confirmed
    activate_deposit_hold(db, payment.booking)
    db.commit()
    db.refresh(payment)
    return payment
