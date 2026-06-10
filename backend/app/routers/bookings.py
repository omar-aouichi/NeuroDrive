from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.deps import get_current_user, require_role
from app.models import Booking, BookingStatus, Car, User, UserRole
from app.schemas import BookingCreate, BookingRead
from app.services.bookings import create_booking
from app.services.cars import serialize_car


router = APIRouter(prefix="/bookings", tags=["bookings"])


def serialize_booking(booking: Booking) -> BookingRead:
    data = BookingRead.model_validate(booking)
    return data.model_copy(update={"car": serialize_car(booking.car) if booking.car else None})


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
    booking = create_booking(db, current_user, car, payload.start_date, payload.end_date)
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
    booking = db.get(Booking, booking_id)
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    is_renter = booking.renter_id == current_user.id
    is_owner = booking.car.owner_id == current_user.id
    if not (is_renter or is_owner):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Booking belongs to another user")
    if booking.status in {BookingStatus.completed, BookingStatus.cancelled}:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Booking cannot be cancelled")
    booking.status = BookingStatus.cancelled
    db.commit()
    db.refresh(booking)
    return serialize_booking(booking)
