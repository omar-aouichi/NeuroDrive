from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.deps import require_role
from app.models import Booking, BookingStatus, Review, User, UserRole
from app.schemas import ReviewCreate, ReviewRead


router = APIRouter(prefix="/reviews", tags=["reviews"])


def serialize_review(review: Review) -> ReviewRead:
    return ReviewRead.model_validate(review).model_copy(
        update={"reviewer_name": review.reviewer.full_name if review.reviewer else None}
    )


@router.get("/cars/{car_id}", response_model=list[ReviewRead])
def car_reviews(car_id: int, db: Session = Depends(get_db)) -> list[ReviewRead]:
    reviews = db.query(Review).filter(Review.car_id == car_id).order_by(Review.created_at.desc()).all()
    return [serialize_review(review) for review in reviews]


@router.post("", response_model=ReviewRead, status_code=status.HTTP_201_CREATED)
def create_review(
    payload: ReviewCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.renter)),
) -> ReviewRead:
    booking = db.get(Booking, payload.booking_id)
    if not booking or booking.renter_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    if booking.status not in {BookingStatus.confirmed, BookingStatus.completed}:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Only paid bookings can be reviewed")
    if booking.review:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Booking already has a review")

    review = Review(
        booking_id=booking.id,
        car_id=booking.car_id,
        reviewer_id=current_user.id,
        rating=payload.rating,
        comment=payload.comment,
    )
    db.add(review)
    db.commit()
    db.refresh(review)
    return serialize_review(review)
