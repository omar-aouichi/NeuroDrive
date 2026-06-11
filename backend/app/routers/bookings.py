from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.deps import get_current_user, require_role
from app.models import (
    Booking,
    BookingStatus,
    Car,
    DepositStatus,
    ModerationQueueItem,
    Notification,
    NotificationChannel,
    SecurityDeposit,
    TripInspection,
    TripInspectionStatus,
    TripInspectionType,
    User,
    UserRole,
)
from app.schemas import BookingCreate, BookingRead, RentalContractRead, TripInspectionCreate, TripInspectionRead
from app.services.bookings import add_booking_timeline, create_booking, ensure_contract, rental_days
from app.services.cars import serialize_car


router = APIRouter(prefix="/bookings", tags=["bookings"])
ADMIN_ROLES = (UserRole.admin, UserRole.super_admin)


def inspection_for(booking: Booking, inspection_type: TripInspectionType) -> TripInspection | None:
    return next((item for item in booking.inspections if item.inspection_type == inspection_type), None)


def serialize_booking(booking: Booking) -> BookingRead:
    data = BookingRead.model_validate(booking)
    pickup = inspection_for(booking, TripInspectionType.pickup)
    return_inspection = inspection_for(booking, TripInspectionType.return_)
    return data.model_copy(
        update={
            "car": serialize_car(booking.car) if booking.car else None,
            "deposit_status": booking.security_deposit.status if booking.security_deposit else None,
            "insurance_name": booking.insurance_selection.name if booking.insurance_selection else None,
            "contract_url": booking.rental_contract.pdf_url if booking.rental_contract else None,
            "pickup_status": pickup.status if pickup else None,
            "return_status": return_inspection.status if return_inspection else None,
        }
    )


def notify(db: Session, user_id: int, title: str, body: str, metadata: dict | None = None) -> None:
    db.add(
        Notification(
            user_id=user_id,
            channel=NotificationChannel.in_app,
            title=title,
            body=body,
            metadata_json=metadata,
        )
    )


def load_booking(db: Session, booking_id: int) -> Booking:
    booking = db.get(Booking, booking_id)
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    return booking


def assert_trip_participant(current_user: User, booking: Booking) -> None:
    if current_user.role in ADMIN_ROLES:
        return
    if current_user.id not in {booking.renter_id, booking.car.owner_id}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Booking belongs to another user")


def assert_owner(current_user: User, booking: Booking) -> None:
    if current_user.role in ADMIN_ROLES:
        return
    if current_user.id != booking.car.owner_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only the owner can perform this step")


def assert_renter(current_user: User, booking: Booking) -> None:
    if current_user.id != booking.renter_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only the renter can perform this step")


def release_deposit_after_delay(deposit: SecurityDeposit | None) -> None:
    if not deposit:
        return
    deposit.status = DepositStatus.release_scheduled
    deposit.release_scheduled_at = datetime.utcnow() + timedelta(hours=deposit.release_delay_hours)


def return_fee_summary(booking: Booking, pickup: TripInspection, payload: TripInspectionCreate) -> dict:
    fuel_delta = pickup.fuel_level_percent - payload.fuel_level_percent
    mileage_delta = max(0, payload.mileage - pickup.mileage)
    included_km = 0 if booking.unlimited_mileage else rental_days(booking.start_date, booking.end_date) * booking.mileage_limit_km_per_day
    extra_km = 0 if booking.unlimited_mileage else max(0, mileage_delta - included_km)
    late_fee = payload.late_return_hours * max(2500, int(booking.car.daily_rate_cents / 8))
    fuel_fee = max(0, fuel_delta) * 250
    mileage_fee = extra_km * booking.extra_mileage_rate_cents
    total = late_fee + fuel_fee + mileage_fee + payload.damage_fee_cents + payload.cleaning_fee_cents
    before_photos = pickup.photo_urls or []
    after_photos = payload.photo_urls or []
    return {
        "fuel_delta_percent": -fuel_delta,
        "mileage_delta_km": mileage_delta,
        "included_km": included_km,
        "extra_km": extra_km,
        "late_fee_cents": late_fee,
        "fuel_fee_cents": fuel_fee,
        "mileage_fee_cents": mileage_fee,
        "total_extra_fee_cents": total,
        "comparison_summary": {
            "before_photo_count": len(before_photos),
            "after_photo_count": len(after_photos),
            "paired_photo_count": min(len(before_photos), len(after_photos)),
            "unpaired_before_photos": max(0, len(before_photos) - len(after_photos)),
            "unpaired_after_photos": max(0, len(after_photos) - len(before_photos)),
            "fuel_difference_percent": payload.fuel_level_percent - pickup.fuel_level_percent,
            "mileage_difference_km": mileage_delta,
            "ai_damage_detection": "review_recommended" if payload.damage_fee_cents or payload.reported_problem else "no_obvious_issue",
        },
    }


@router.post("", response_model=BookingRead, status_code=status.HTTP_201_CREATED)
def book_car(
    payload: BookingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.renter)),
) -> BookingRead:
    car = db.get(Car, payload.car_id)
    if not car or not car.is_active:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Car not found")
    if car.owner_id == current_user.id:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Owners cannot book their own car")
    booking = create_booking(
        db,
        current_user,
        car,
        payload.start_date,
        payload.end_date,
        insurance_product_id=payload.insurance_product_id,
        cancellation_policy_type=payload.cancellation_policy_type,
        pickup_location_type=payload.pickup_location_type,
        delivery_address=payload.delivery_address,
        delivery_distance_km=payload.delivery_distance_km,
        scheduled_return_at=payload.scheduled_return_at,
        mileage_limit_km_per_day=payload.mileage_limit_km_per_day,
        extra_mileage_rate_cents=payload.extra_mileage_rate_cents,
        unlimited_mileage=payload.unlimited_mileage,
        fuel_policy=payload.fuel_policy,
        long_term_mode=payload.long_term_mode,
        weekly_discount_bps=payload.weekly_discount_bps,
        monthly_discount_bps=payload.monthly_discount_bps,
        business_account_id=payload.business_account_id,
    )
    notify(db, car.owner_id, "Booking requested", f"{current_user.full_name} requested {car.make} {car.model}.", {"booking_id": booking.id})
    db.commit()
    db.refresh(booking)
    return serialize_booking(booking)


@router.get("", response_model=list[BookingRead])
def my_bookings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[BookingRead]:
    query = db.query(Booking).order_by(Booking.created_at.desc())
    if current_user.role == UserRole.owner:
        query = query.join(Car).filter(Car.owner_id == current_user.id)
    elif current_user.role == UserRole.renter:
        query = query.filter(Booking.renter_id == current_user.id)
    bookings = query.all()
    return [serialize_booking(booking) for booking in bookings]


@router.patch("/{booking_id}/cancel", response_model=BookingRead)
def cancel_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> BookingRead:
    booking = load_booking(db, booking_id)
    assert_trip_participant(current_user, booking)
    if booking.status in {BookingStatus.completed, BookingStatus.cancelled, BookingStatus.active, BookingStatus.return_started}:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Booking cannot be cancelled")
    booking.status = BookingStatus.cancelled
    add_booking_timeline(db, booking, "booking.cancelled", "Booking cancelled", current_user)
    if booking.security_deposit:
        booking.security_deposit.status = DepositStatus.released
        booking.security_deposit.released_at = datetime.utcnow()
        booking.security_deposit.released_cents = booking.security_deposit.amount_cents
    notify(db, booking.renter_id, "Booking cancelled", f"Booking #{booking.id} has been cancelled.", {"booking_id": booking.id})
    notify(db, booking.car.owner_id, "Booking cancelled", f"Booking #{booking.id} has been cancelled.", {"booking_id": booking.id})
    db.commit()
    db.refresh(booking)
    return serialize_booking(booking)


@router.patch("/{booking_id}/owner-ready", response_model=BookingRead)
def owner_confirms_ready(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> BookingRead:
    booking = load_booking(db, booking_id)
    assert_owner(current_user, booking)
    if booking.status != BookingStatus.confirmed:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Booking must be paid and confirmed first")
    booking.status = BookingStatus.owner_ready
    add_booking_timeline(db, booking, "owner.ready", "Owner confirmed the car is ready", current_user)
    notify(db, booking.renter_id, "Car ready for pickup", f"{booking.car.make} {booking.car.model} is ready for inspection.", {"booking_id": booking.id})
    db.commit()
    db.refresh(booking)
    return serialize_booking(booking)


@router.patch("/{booking_id}/pickup/start", response_model=BookingRead)
def renter_starts_pickup(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.renter)),
) -> BookingRead:
    booking = load_booking(db, booking_id)
    assert_renter(current_user, booking)
    if booking.status not in {BookingStatus.confirmed, BookingStatus.owner_ready}:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Pickup can only start after confirmation")
    booking.status = BookingStatus.pickup_started
    add_booking_timeline(db, booking, "pickup.started", "Renter started pickup", current_user)
    notify(db, booking.car.owner_id, "Pickup started", f"{current_user.full_name} started pickup inspection.", {"booking_id": booking.id})
    db.commit()
    db.refresh(booking)
    return serialize_booking(booking)


@router.post("/{booking_id}/pickup/inspection", response_model=TripInspectionRead, status_code=status.HTTP_201_CREATED)
def submit_pickup_inspection(
    booking_id: int,
    payload: TripInspectionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.renter)),
) -> TripInspection:
    booking = load_booking(db, booking_id)
    assert_renter(current_user, booking)
    if inspection_for(booking, TripInspectionType.pickup):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Pickup inspection already exists")
    if booking.status not in {BookingStatus.confirmed, BookingStatus.owner_ready, BookingStatus.pickup_started}:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Pickup inspection is not available")
    if not payload.photo_urls or not payload.renter_signature:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Pickup photos and renter signature are required")
    inspection = TripInspection(
        booking_id=booking.id,
        inspection_type=TripInspectionType.pickup,
        performed_by=current_user.id,
        status=TripInspectionStatus.approved,
        photo_urls=payload.photo_urls,
        fuel_level_percent=payload.fuel_level_percent,
        mileage=payload.mileage,
        checklist=payload.checklist,
        condition_notes=payload.condition_notes,
        renter_signature=payload.renter_signature,
        owner_signature=payload.owner_signature,
        submitted_at=datetime.utcnow(),
    )
    db.add(inspection)
    booking.status = BookingStatus.active
    add_booking_timeline(db, booking, "pickup.inspection_completed", "Pickup inspection completed and trip started", current_user)
    notify(db, booking.car.owner_id, "Trip started", f"Pickup inspection approved for booking #{booking.id}.", {"booking_id": booking.id})
    db.commit()
    db.refresh(inspection)
    return inspection


@router.patch("/{booking_id}/return/start", response_model=BookingRead)
def renter_starts_return(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> BookingRead:
    booking = load_booking(db, booking_id)
    assert_trip_participant(current_user, booking)
    if booking.status != BookingStatus.active:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Return can only start during an active trip")
    booking.status = BookingStatus.return_started
    add_booking_timeline(db, booking, "return.started", "Return inspection started", current_user)
    notify(db, booking.car.owner_id, "Return started", f"Return inspection is ready for booking #{booking.id}.", {"booking_id": booking.id})
    db.commit()
    db.refresh(booking)
    return serialize_booking(booking)


@router.post("/{booking_id}/return/inspection", response_model=TripInspectionRead, status_code=status.HTTP_201_CREATED)
def submit_return_inspection(
    booking_id: int,
    payload: TripInspectionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> TripInspection:
    booking = load_booking(db, booking_id)
    assert_trip_participant(current_user, booking)
    if inspection_for(booking, TripInspectionType.return_):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Return inspection already exists")
    pickup = inspection_for(booking, TripInspectionType.pickup)
    if not pickup:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Pickup inspection is required before return")
    if booking.status not in {BookingStatus.active, BookingStatus.return_started}:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Return inspection is not available")

    fees = return_fee_summary(booking, pickup, payload)
    problem = bool(payload.reported_problem or payload.damage_fee_cents or payload.cleaning_fee_cents or fees["total_extra_fee_cents"])
    inspection = TripInspection(
        booking_id=booking.id,
        inspection_type=TripInspectionType.return_,
        performed_by=current_user.id,
        status=TripInspectionStatus.problem_reported if problem else TripInspectionStatus.approved,
        photo_urls=payload.photo_urls,
        fuel_level_percent=payload.fuel_level_percent,
        mileage=payload.mileage,
        checklist=payload.checklist,
        condition_notes=payload.condition_notes,
        renter_signature=payload.renter_signature,
        owner_signature=payload.owner_signature,
        comparison_summary=fees["comparison_summary"],
        late_fee_cents=fees["late_fee_cents"],
        damage_fee_cents=payload.damage_fee_cents,
        cleaning_fee_cents=payload.cleaning_fee_cents,
        fuel_fee_cents=fees["fuel_fee_cents"],
        mileage_fee_cents=fees["mileage_fee_cents"],
        total_extra_fee_cents=fees["total_extra_fee_cents"],
        admin_review_required=problem,
        submitted_at=datetime.utcnow(),
    )
    db.add(inspection)
    booking.extra_fee_cents = fees["total_extra_fee_cents"]
    booking.total_cents = booking.base_total_cents + booking.insurance_total_cents + booking.delivery_fee_cents + booking.extra_fee_cents
    if problem:
        booking.status = BookingStatus.pending_admin_review
        add_booking_timeline(db, booking, "return.problem_reported", "Return inspection flagged a problem", current_user, fees["comparison_summary"])
        if booking.security_deposit:
            booking.security_deposit.status = DepositStatus.disputed
        db.add(
            ModerationQueueItem(
                queue_type="return_problem",
                entity_type="booking",
                entity_id=str(booking.id),
                priority="high" if payload.damage_fee_cents else "normal",
                summary=f"Return inspection needs admin review for booking #{booking.id}",
                metadata_json=fees["comparison_summary"],
            )
        )
        notify(db, booking.renter_id, "Return under review", "Admin will review return fees before deposit is charged.", {"booking_id": booking.id})
        notify(db, booking.car.owner_id, "Return under review", "Admin will review the return inspection and any fees.", {"booking_id": booking.id})
    else:
        booking.status = BookingStatus.completed
        add_booking_timeline(db, booking, "return.completed", "Return inspection completed", current_user, fees["comparison_summary"])
        release_deposit_after_delay(booking.security_deposit)
        notify(db, booking.renter_id, "Trip completed", "Deposit release is scheduled after the review delay.", {"booking_id": booking.id})
    db.commit()
    db.refresh(inspection)
    return inspection


@router.get("/{booking_id}/inspections", response_model=list[TripInspectionRead])
def booking_inspections(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[TripInspection]:
    booking = load_booking(db, booking_id)
    assert_trip_participant(current_user, booking)
    return db.query(TripInspection).filter(TripInspection.booking_id == booking_id).order_by(TripInspection.created_at.asc()).all()


@router.get("/{booking_id}/contract", response_model=RentalContractRead)
def booking_contract(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> RentalContractRead:
    booking = load_booking(db, booking_id)
    assert_trip_participant(current_user, booking)
    contract = ensure_contract(db, booking)
    db.commit()
    db.refresh(contract)
    return RentalContractRead.model_validate(contract)
