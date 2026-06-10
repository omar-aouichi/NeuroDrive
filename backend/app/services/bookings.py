from datetime import date

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models import Booking, Car, User
from app.services.cars import car_has_overlap


def rental_days(start_date: date, end_date: date) -> int:
    return (end_date - start_date).days + 1


def create_booking(db: Session, renter: User, car: Car, start_date: date, end_date: date) -> Booking:
    if start_date < car.availability_start or end_date > car.availability_end:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Requested dates are outside the car availability window",
        )
    if car_has_overlap(db, car.id, start_date, end_date):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Car is already booked for those dates")

    total_cents = rental_days(start_date, end_date) * car.daily_rate_cents
    booking = Booking(
        car_id=car.id,
        renter_id=renter.id,
        start_date=start_date,
        end_date=end_date,
        total_cents=total_cents,
    )
    db.add(booking)
    db.commit()
    db.refresh(booking)
    return booking
