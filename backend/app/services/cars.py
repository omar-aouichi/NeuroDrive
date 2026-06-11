from datetime import date

from sqlalchemy import and_, literal, select
from sqlalchemy.orm import Session

from app.models import Booking, BookingStatus, Car, CertificationStatus, LegalCertification, User
from app.schemas import CarRead


ACTIVE_BOOKING_STATUSES = (
    BookingStatus.pending,
    BookingStatus.confirmed,
    BookingStatus.owner_ready,
    BookingStatus.pickup_started,
    BookingStatus.active,
    BookingStatus.return_started,
    BookingStatus.pending_admin_review,
)


def owner_is_verified(owner: User) -> bool:
    return bool(owner.certification and owner.certification.status == CertificationStatus.verified)


def car_has_overlap(db: Session, car_id: int, start_date: date, end_date: date) -> bool:
    stmt = select(Booking.id).where(
        Booking.car_id == car_id,
        Booking.status.in_(ACTIVE_BOOKING_STATUSES),
        Booking.start_date <= end_date,
        Booking.end_date >= start_date,
    )
    return db.execute(stmt).first() is not None


def serialize_car(car: Car) -> CarRead:
    reviews = car.reviews or []
    average_rating = round(sum(review.rating for review in reviews) / len(reviews), 2) if reviews else None
    certification = car.owner.certification if car.owner else None
    return CarRead.model_validate(car).model_copy(
        update={
            "owner_name": car.owner.full_name if car.owner else None,
            "certification_status": certification.status if certification else None,
            "average_rating": average_rating,
            "review_count": len(reviews),
        }
    )


def search_available_cars(
    db: Session,
    location: str | None = None,
    available_from: date | None = None,
    available_to: date | None = None,
    electric: bool | None = None,
    min_price_cents: int | None = None,
    max_price_cents: int | None = None,
) -> list[Car]:
    stmt = (
        select(Car)
        .join(User, Car.owner_id == User.id)
        .join(LegalCertification, LegalCertification.owner_id == User.id)
        .where(
            Car.is_active.is_(True),
            LegalCertification.status == CertificationStatus.verified,
        )
        .order_by(Car.autonomy_score.desc(), Car.daily_rate_cents.asc())
    )
    if location:
        search = f"%{location}%"
        stmt = stmt.where(
            (Car.location_city.ilike(search))
            | (Car.location_country.ilike(search))
            | (Car.pickup_address.ilike(search))
            | (Car.make.ilike(search))
            | (Car.model.ilike(search))
            | ((Car.make + literal(" ") + Car.model).ilike(search))
            | ((Car.model + literal(" ") + Car.make).ilike(search))
            | (Car.category.ilike(search))
            | (User.full_name.ilike(search))
        )
    if electric is not None:
        stmt = stmt.where(Car.electric.is_(electric))
    if min_price_cents is not None:
        stmt = stmt.where(Car.daily_rate_cents >= min_price_cents)
    if max_price_cents is not None:
        stmt = stmt.where(Car.daily_rate_cents <= max_price_cents)
    if available_from and available_to:
        stmt = stmt.where(
            and_(
                Car.availability_start <= available_from,
                Car.availability_end >= available_to,
            )
        )

    cars = list(db.scalars(stmt).unique())
    if available_from and available_to:
        cars = [car for car in cars if not car_has_overlap(db, car.id, available_from, available_to)]
    return cars
