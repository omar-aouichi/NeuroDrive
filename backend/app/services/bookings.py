from datetime import date, datetime

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models import (
    BlacklistEntry,
    BlacklistSubjectType,
    Booking,
    BookingInsurance,
    BookingStatus,
    BookingTimelineEvent,
    CancellationPolicyType,
    Car,
    DepositTransaction,
    DepositTransactionKind,
    FuelPolicyType,
    InsuranceProduct,
    PriceTransparencySnapshot,
    RentalContract,
    SecurityDeposit,
    User,
    UserAccountState,
    UserTrustProfile,
    VehicleEligibilityRule,
    VehicleOperationalProfile,
)
from app.services.cars import car_has_overlap


def normalize_blacklist_value(value: str | None) -> str | None:
    if not value:
        return None
    return "".join(str(value).strip().lower().split())


def reject_if_blacklisted(db: Session, renter: User, car: Car) -> None:
    profile = db.query(VehicleOperationalProfile).filter(VehicleOperationalProfile.car_id == car.id).first()
    values = [
        (BlacklistSubjectType.email, renter.email),
        (BlacklistSubjectType.phone, renter.phone),
        (BlacklistSubjectType.vin, profile.vin if profile else None),
        (BlacklistSubjectType.license_plate, profile.license_plate if profile else None),
    ]
    for subject_type, raw_value in values:
        normalized = normalize_blacklist_value(raw_value)
        if not normalized:
            continue
        entry = (
            db.query(BlacklistEntry)
            .filter(
                BlacklistEntry.subject_type == subject_type,
                BlacklistEntry.normalized_value == normalized,
                BlacklistEntry.active.is_(True),
            )
            .first()
        )
        if entry and (not entry.expires_at or entry.expires_at > datetime.utcnow()):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=f"Booking rejected by blacklist: {subject_type.value}")


def add_booking_timeline(db: Session, booking: Booking, event_type: str, title: str, actor: User | None = None, metadata: dict | None = None) -> None:
    db.add(
        BookingTimelineEvent(
            booking_id=booking.id,
            event_type=event_type,
            title=title,
            actor_id=actor.id if actor else None,
            metadata_json=metadata,
        )
    )


def rental_days(start_date: date, end_date: date) -> int:
    return (end_date - start_date).days + 1


def estimate_renter_risk(db: Session, renter: User) -> int:
    profile = db.query(UserTrustProfile).filter(UserTrustProfile.user_id == renter.id).first()
    if profile:
        return max(0, min(100, profile.risk_score))
    completed = db.query(Booking).filter(Booking.renter_id == renter.id).count()
    account_age_days = max(0, (date.today() - renter.created_at.date()).days)
    score = 35
    if completed >= 3:
        score -= 12
    if account_age_days >= 30:
        score -= 8
    return max(5, min(100, score))


def delivery_fee_cents(distance_km: float | None) -> int:
    if not distance_km:
        return 0
    return int(1000 + min(distance_km, 100) * 450)


def eligibility_rules_for(db: Session, car: Car) -> list[VehicleEligibilityRule]:
    return (
        db.query(VehicleEligibilityRule)
        .filter(
            VehicleEligibilityRule.active.is_(True),
            (VehicleEligibilityRule.car_id == car.id) | (VehicleEligibilityRule.category == car.category),
        )
        .all()
    )


def enforce_vehicle_eligibility(db: Session, renter: User, car: Car, risk_score: int) -> int:
    completed = db.query(Booking).filter(Booking.renter_id == renter.id, Booking.status == BookingStatus.completed).count()
    account_age_days = max(0, (date.today() - renter.created_at.date()).days)
    trust_score = max(0, 100 - risk_score)
    extra_deposit_bps = 0
    for rule in eligibility_rules_for(db, car):
        if account_age_days < rule.min_account_age_days:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Renter account is too new for this vehicle")
        if completed < rule.min_completed_bookings:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="More completed trips are required for this vehicle")
        if trust_score < rule.min_trust_score:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Trust score is too low for this vehicle")
        extra_deposit_bps = max(extra_deposit_bps, rule.higher_deposit_bps)
    return extra_deposit_bps


def deposit_amount_cents(car: Car, risk_score: int, days: int = 1, insurance_product: InsuranceProduct | None = None, eligibility_bps: int = 0) -> int:
    amount = max(car.daily_rate_cents * 3, 250000)
    amount += max(0, days - 3) * int(car.daily_rate_cents * 0.35)
    if risk_score >= 55:
        amount = int(amount * 1.35)
    if car.daily_rate_cents >= 12000 or car.category.lower() in {"luxury", "sports", "executive ev", "electric suv"}:
        amount = int(amount * 1.25)
    if insurance_product and insurance_product.coverage_type.value == "full_protection":
        amount = int(amount * 0.85)
    elif insurance_product and insurance_product.coverage_type.value == "basic":
        amount = int(amount * 1.1)
    if eligibility_bps:
        amount = int(amount * (10000 + eligibility_bps) / 10000)
    return max(50000, amount)


def build_contract_snapshot(booking: Booking) -> dict:
    car = booking.car
    renter = booking.renter
    owner = car.owner if car else None
    insurance = booking.insurance_selection
    return {
        "owner": {"id": owner.id, "name": owner.full_name, "email": owner.email, "phone": owner.phone} if owner else None,
        "renter": {"id": renter.id, "name": renter.full_name, "email": renter.email, "phone": renter.phone} if renter else None,
        "vehicle": {
            "id": car.id,
            "make": car.make,
            "model": car.model,
            "year": car.year,
            "license_city": car.location_city,
            "pickup_address": car.pickup_address,
        } if car else None,
        "rental_dates": {"start_date": booking.start_date.isoformat(), "end_date": booking.end_date.isoformat()},
        "price": {
            "base_total_cents": booking.base_total_cents,
            "insurance_total_cents": booking.insurance_total_cents,
            "delivery_fee_cents": booking.delivery_fee_cents,
            "total_cents": booking.total_cents,
            "currency": car.currency if car else "MAD",
        },
        "deposit_cents": booking.deposit_cents,
        "insurance_option": insurance.name if insurance else "none",
        "fuel_policy": "Return with the same documented fuel or charge level recorded at pickup.",
        "mileage_limit": "250 km/day included; extra mileage is calculated at return inspection.",
        "late_return_policy": "Late return fees are calculated from the documented return time and owner policy.",
        "damage_policy": "Damage claims must include before/after photos, owner proof, renter response, and admin review before deposit charge.",
        "cancellation_policy": booking.cancellation_policy_type.value,
        "digital_signature": {"renter_required": True, "owner_required": True},
    }


def ensure_contract(db: Session, booking: Booking) -> RentalContract:
    if booking.rental_contract:
        return booking.rental_contract
    contract = RentalContract(
        booking_id=booking.id,
        pdf_url=f"/uploads/contracts/booking-{booking.id}.pdf",
        content_json=build_contract_snapshot(booking),
    )
    db.add(contract)
    return contract


def create_security_deposit(db: Session, booking: Booking) -> SecurityDeposit:
    deposit = SecurityDeposit(
        booking_id=booking.id,
        renter_id=booking.renter_id,
        amount_cents=booking.deposit_cents,
        currency=booking.car.currency,
        authorized_at=datetime.utcnow(),
    )
    db.add(deposit)
    db.flush()
    db.add(
        DepositTransaction(
            deposit_id=deposit.id,
            kind=DepositTransactionKind.authorization,
            amount_cents=deposit.amount_cents,
            memo="Deposit authorization created at booking time",
        )
    )
    return deposit


def create_booking(
    db: Session,
    renter: User,
    car: Car,
    start_date: date,
    end_date: date,
    insurance_product_id: int | None = None,
    cancellation_policy_type: CancellationPolicyType = CancellationPolicyType.moderate,
    pickup_location_type: str = "owner_location",
    delivery_address: str | None = None,
    delivery_distance_km: float | None = None,
    scheduled_return_at: datetime | None = None,
    mileage_limit_km_per_day: int = 300,
    extra_mileage_rate_cents: int = 200,
    unlimited_mileage: bool = False,
    fuel_policy: FuelPolicyType = FuelPolicyType.same_to_same,
    long_term_mode: bool = False,
    weekly_discount_bps: int = 0,
    monthly_discount_bps: int = 0,
    business_account_id: int | None = None,
) -> Booking:
    if start_date < car.availability_start or end_date > car.availability_end:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Requested dates are outside the car availability window",
        )
    if car_has_overlap(db, car.id, start_date, end_date):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Car is already booked for those dates")
    reject_if_blacklisted(db, renter, car)
    trust_profile = db.query(UserTrustProfile).filter(UserTrustProfile.user_id == renter.id).first()
    if trust_profile and trust_profile.account_state in {UserAccountState.suspended, UserAccountState.banned}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Renter account is blocked from creating bookings")
    unresolved_booking = (
        db.query(Booking)
        .filter(
            Booking.renter_id == renter.id,
            Booking.blocked_until_resolved.is_(True),
            Booking.status.in_([BookingStatus.late_return, BookingStatus.no_show]),
        )
        .first()
    )
    if unresolved_booking:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Resolve the previous trip issue before creating a new booking")

    risk_score = estimate_renter_risk(db, renter)
    if risk_score >= 85:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Booking requires risk review before checkout")
    if risk_score >= 65 and car.daily_rate_cents >= 12000:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Luxury cars are limited for this renter risk level")

    eligibility_deposit_bps = enforce_vehicle_eligibility(db, renter, car, risk_score)
    days = rental_days(start_date, end_date)
    base_total = days * car.daily_rate_cents
    if long_term_mode and days >= 30 and monthly_discount_bps:
        base_total = int(base_total * (10000 - monthly_discount_bps) / 10000)
    elif long_term_mode and days >= 7 and weekly_discount_bps:
        base_total = int(base_total * (10000 - weekly_discount_bps) / 10000)
    insurance_total = 0
    insurance_product: InsuranceProduct | None = None
    if insurance_product_id:
        insurance_product = db.get(InsuranceProduct, insurance_product_id)
        if not insurance_product or not insurance_product.active:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Insurance product not found")
        insurance_total = days * insurance_product.daily_rate_cents
    delivery_fee = delivery_fee_cents(delivery_distance_km)
    deposit_cents = deposit_amount_cents(car, risk_score, days, insurance_product, eligibility_deposit_bps)
    manual_review = risk_score >= 55 or car.daily_rate_cents >= 12000

    booking = Booking(
        car_id=car.id,
        renter_id=renter.id,
        start_date=start_date,
        end_date=end_date,
        base_total_cents=base_total,
        insurance_total_cents=insurance_total,
        delivery_fee_cents=delivery_fee,
        total_cents=base_total + insurance_total + delivery_fee,
        deposit_cents=deposit_cents,
        insurance_product_id=insurance_product_id,
        cancellation_policy_type=cancellation_policy_type,
        pickup_location_type=pickup_location_type,
        delivery_address=delivery_address,
        delivery_distance_km=delivery_distance_km,
        scheduled_return_at=scheduled_return_at,
        mileage_limit_km_per_day=mileage_limit_km_per_day,
        extra_mileage_rate_cents=extra_mileage_rate_cents,
        unlimited_mileage=unlimited_mileage,
        fuel_policy=fuel_policy,
        long_term_mode=long_term_mode,
        weekly_discount_bps=weekly_discount_bps,
        monthly_discount_bps=monthly_discount_bps,
        business_account_id=business_account_id,
        renter_risk_score=risk_score,
        manual_review_required=manual_review,
    )
    db.add(booking)
    db.flush()

    if insurance_product:
        db.add(
            BookingInsurance(
                booking_id=booking.id,
                product_id=insurance_product.id,
                coverage_type=insurance_product.coverage_type,
                name=insurance_product.name,
                daily_rate_cents=insurance_product.daily_rate_cents,
                days=days,
                total_cents=insurance_total,
                currency=insurance_product.currency,
                terms_snapshot=insurance_product.terms_text,
                document_url=f"/uploads/insurance/booking-{booking.id}.pdf",
            )
        )

    create_security_deposit(db, booking)
    ensure_contract(db, booking)
    service_fee = int(booking.total_cents * 0.08)
    tax = int(service_fee * 0.2)
    db.add(
        PriceTransparencySnapshot(
            booking_id=booking.id,
            daily_rate_cents=car.daily_rate_cents,
            days=days,
            insurance_cents=insurance_total,
            delivery_fee_cents=delivery_fee,
            service_fee_cents=service_fee,
            tax_cents=tax,
            deposit_cents=deposit_cents,
            total_pay_now_cents=booking.total_cents + service_fee + tax,
        )
    )
    add_booking_timeline(db, booking, "booking.created", "Booking created", renter, {"total_cents": booking.total_cents})
    db.commit()
    db.refresh(booking)
    return booking
