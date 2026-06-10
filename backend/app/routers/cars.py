from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.deps import get_current_user, require_role
from app.models import Car, CertificationStatus, User, UserRole
from app.schemas import CarCreate, CarRead, CarUpdate
from app.services.cars import search_available_cars, serialize_car


router = APIRouter(prefix="/cars", tags=["cars"])


def ensure_verified_owner(owner: User) -> None:
    if not owner.certification or owner.certification.status != CertificationStatus.verified:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Owners must have a verified legal certification before listing cars",
        )


@router.get("", response_model=list[CarRead])
def list_cars(
    location: str | None = None,
    available_from: date | None = None,
    available_to: date | None = None,
    electric: bool | None = None,
    min_price_cents: int | None = Query(default=None, ge=0),
    max_price_cents: int | None = Query(default=None, ge=0),
    db: Session = Depends(get_db),
) -> list[CarRead]:
    if (available_from and not available_to) or (available_to and not available_from):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Provide both availability dates")
    if available_from and available_to and available_to < available_from:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="available_to must follow available_from")

    cars = search_available_cars(
        db,
        location=location,
        available_from=available_from,
        available_to=available_to,
        electric=electric,
        min_price_cents=min_price_cents,
        max_price_cents=max_price_cents,
    )
    return [serialize_car(car) for car in cars]


@router.get("/mine", response_model=list[CarRead])
def my_cars(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.owner)),
) -> list[CarRead]:
    cars = db.query(Car).filter(Car.owner_id == current_user.id).order_by(Car.created_at.desc()).all()
    return [serialize_car(car) for car in cars]


@router.post("", response_model=CarRead, status_code=status.HTTP_201_CREATED)
def create_car(
    payload: CarCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.owner)),
) -> CarRead:
    ensure_verified_owner(current_user)
    car = Car(owner_id=current_user.id, **payload.model_dump())
    db.add(car)
    db.commit()
    db.refresh(car)
    return serialize_car(car)


@router.get("/{car_id}", response_model=CarRead)
def get_car(car_id: int, db: Session = Depends(get_db)) -> CarRead:
    car = db.get(Car, car_id)
    if not car or not car.is_active:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Car not found")
    return serialize_car(car)


@router.patch("/{car_id}", response_model=CarRead)
def update_car(
    car_id: int,
    payload: CarUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.owner)),
) -> CarRead:
    ensure_verified_owner(current_user)
    car = db.get(Car, car_id)
    if not car or car.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Car not found")

    data = payload.model_dump(exclude_unset=True)
    start = data.get("availability_start", car.availability_start)
    end = data.get("availability_end", car.availability_end)
    if end < start:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="availability_end must follow start")

    for key, value in data.items():
        setattr(car, key, value)
    db.commit()
    db.refresh(car)
    return serialize_car(car)


@router.delete("/{car_id}", status_code=status.HTTP_204_NO_CONTENT)
def deactivate_car(
    car_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.owner)),
) -> None:
    car = db.get(Car, car_id)
    if not car or car.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Car not found")
    car.is_active = False
    db.commit()
