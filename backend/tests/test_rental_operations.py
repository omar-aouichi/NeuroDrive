import os
from datetime import date, datetime, timedelta

os.environ.setdefault("DATABASE_URL", "sqlite+pysqlite:///:memory:")
os.environ.setdefault("JWT_SECRET", "test-secret-that-is-long-enough")

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
from app.core.security import create_access_token, hash_password
from app.main import app
from app.models import (
    BlacklistEntry,
    BlacklistSubjectType,
    Booking,
    BookingStatus,
    Car,
    CertificationStatus,
    DamageClaimStatus,
    DepositStatus,
    DocumentKind,
    DocumentStatus,
    InsuranceCoverageType,
    InsuranceProduct,
    LegalCertification,
    User,
    UserRole,
    UserTrustProfile,
    VerificationDocument,
)


engine = create_engine(
    "sqlite+pysqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


def reset_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def auth_headers(user: User) -> dict[str, str]:
    token = create_access_token(str(user.id), {"role": user.role.value})
    return {"Authorization": f"Bearer {token}"}


def seed_core():
    reset_db()
    db = TestingSessionLocal()
    owner = User(email="owner@test.ma", password_hash=hash_password("OwnerPass123!"), full_name="Owner Pro", phone="+212600000001", role=UserRole.owner)
    renter = User(email="renter@test.ma", password_hash=hash_password("RenterPass123!"), full_name="Renter Pro", phone="+212600000002", role=UserRole.renter)
    admin = User(email="admin@test.ma", password_hash=hash_password("AdminPass123!"), full_name="Admin Pro", phone="+212600000003", role=UserRole.super_admin)
    db.add_all([owner, renter, admin])
    db.flush()
    db.add(LegalCertification(owner_id=owner.id, document_name="Rental license", issuing_authority="MA", certificate_number="CERT-1", status=CertificationStatus.verified))
    db.add(UserTrustProfile(user_id=renter.id, account_state="active", risk_score=18, risk_level="low"))
    car = Car(
        owner_id=owner.id,
        make="Dacia",
        model="Duster",
        year=2024,
        category="crossover",
        location_city="Tangier",
        location_country="Morocco",
        pickup_address="Tangier Ibn Battouta",
        daily_rate_cents=5500,
        currency="MAD",
        availability_start=date.today(),
        availability_end=date.today() + timedelta(days=30),
        is_active=True,
    )
    insurance = InsuranceProduct(name="Premium insurance", coverage_type=InsuranceCoverageType.premium, daily_rate_cents=900, currency="MAD", deductible_cents=75000, active=True)
    db.add_all([car, insurance])
    db.commit()
    db.refresh(owner)
    db.refresh(renter)
    db.refresh(admin)
    db.refresh(car)
    db.refresh(insurance)
    db.close()
    return owner, renter, admin, car, insurance


def test_complete_pickup_return_flow_releases_deposit_after_delay():
    owner, renter, _, car, insurance = seed_core()
    client = TestClient(app)

    booking_response = client.post(
        "/api/bookings",
        headers=auth_headers(renter),
        json={
            "car_id": car.id,
            "start_date": date.today().isoformat(),
            "end_date": (date.today() + timedelta(days=2)).isoformat(),
            "insurance_product_id": insurance.id,
            "delivery_distance_km": 8,
        },
    )
    assert booking_response.status_code == 201
    booking = booking_response.json()
    assert booking["deposit_cents"] > 0
    assert booking["insurance_total_cents"] == 2700

    assert client.post("/api/payments/checkout", headers=auth_headers(renter), json={"booking_id": booking["id"]}).status_code == 201
    assert client.patch(f"/api/bookings/{booking['id']}/owner-ready", headers=auth_headers(owner)).json()["status"] == BookingStatus.owner_ready.value
    assert client.patch(f"/api/bookings/{booking['id']}/pickup/start", headers=auth_headers(renter)).json()["status"] == BookingStatus.pickup_started.value

    pickup = client.post(
        f"/api/bookings/{booking['id']}/pickup/inspection",
        headers=auth_headers(renter),
        json={
            "photo_urls": ["/front.jpg", "/rear.jpg"],
            "fuel_level_percent": 80,
            "mileage": 10000,
            "checklist": {"tires": "ok", "documents": "present"},
            "renter_signature": "Renter Pro",
        },
    )
    assert pickup.status_code == 201

    assert client.patch(f"/api/bookings/{booking['id']}/return/start", headers=auth_headers(renter)).json()["status"] == BookingStatus.return_started.value
    returned = client.post(
        f"/api/bookings/{booking['id']}/return/inspection",
        headers=auth_headers(owner),
        json={
            "photo_urls": ["/front-after.jpg", "/rear-after.jpg"],
            "fuel_level_percent": 80,
            "mileage": 10300,
            "checklist": {"body": "clear", "interior": "clean"},
            "owner_signature": "Owner Pro",
        },
    )
    assert returned.status_code == 201
    assert returned.json()["admin_review_required"] is False

    trips = client.get("/api/bookings", headers=auth_headers(renter)).json()
    assert trips[0]["status"] == BookingStatus.completed.value
    assert trips[0]["deposit_status"] == DepositStatus.release_scheduled.value


def test_damage_claim_admin_decision_deducts_from_deposit():
    owner, renter, admin, car, _ = seed_core()
    client = TestClient(app)
    booking = client.post(
        "/api/bookings",
        headers=auth_headers(renter),
        json={"car_id": car.id, "start_date": date.today().isoformat(), "end_date": date.today().isoformat()},
    ).json()
    client.post("/api/payments/checkout", headers=auth_headers(renter), json={"booking_id": booking["id"]})

    claim = client.post(
        "/api/enterprise/damage-claims",
        headers=auth_headers(owner),
        json={
            "booking_id": booking["id"],
            "title": "Door scratch",
            "description": "Owner uploaded before and after photos for a door scratch.",
            "proof_urls": ["/before.jpg", "/after.jpg"],
            "estimated_repair_cents": 120000,
        },
    )
    assert claim.status_code == 201
    decision = client.patch(
        f"/api/enterprise/admin/damage-claims/{claim.json()['id']}/decision",
        headers=auth_headers(admin),
        json={"status": DamageClaimStatus.accepted.value, "approved_charge_cents": 80000, "admin_notes": "Approved against proof."},
    )
    assert decision.status_code == 200
    assert decision.json()["deposit_deduction_cents"] == 80000
    deposits = client.get("/api/enterprise/deposits", headers=auth_headers(admin)).json()
    assert deposits[0]["charged_cents"] == 80000


def test_expired_vehicle_document_suspends_vehicle():
    owner, _, admin, car, _ = seed_core()
    db = TestingSessionLocal()
    document = VerificationDocument(user_id=owner.id, car_id=car.id, kind=DocumentKind.insurance, status=DocumentStatus.pending_review, expires_at=date.today() - timedelta(days=1))
    db.add(document)
    db.commit()
    db.refresh(document)
    db.close()

    client = TestClient(app)
    response = client.patch(
        f"/api/enterprise/admin/documents/{document.id}/decision",
        headers=auth_headers(admin),
        json={"status": DocumentStatus.expired.value},
    )
    assert response.status_code == 200
    db = TestingSessionLocal()
    assert db.get(Car, car.id).is_active is False
    db.close()


def test_blacklist_rejects_booking_and_payment_card():
    owner, renter, _, car, _ = seed_core()
    db = TestingSessionLocal()
    db.add(
        BlacklistEntry(
            subject_type=BlacklistSubjectType.email,
            value=renter.email,
            normalized_value=renter.email.lower(),
            reason="Blocked renter email for automated rejection test",
            created_by=owner.id,
        )
    )
    db.commit()
    db.close()

    client = TestClient(app)
    rejected = client.post(
        "/api/bookings",
        headers=auth_headers(renter),
        json={"car_id": car.id, "start_date": date.today().isoformat(), "end_date": date.today().isoformat()},
    )
    assert rejected.status_code == 403
    assert "blacklist" in rejected.json()["detail"]

    reset_db()
    owner, renter, _, car, _ = seed_core()
    booking = client.post(
        "/api/bookings",
        headers=auth_headers(renter),
        json={"car_id": car.id, "start_date": date.today().isoformat(), "end_date": date.today().isoformat()},
    ).json()
    db = TestingSessionLocal()
    db.add(
        BlacklistEntry(
            subject_type=BlacklistSubjectType.payment_card,
            value="card_demo_123",
            normalized_value="card_demo_123",
            reason="Blocked payment card fingerprint",
            created_by=owner.id,
        )
    )
    db.commit()
    db.close()
    payment = client.post(
        "/api/payments/checkout",
        headers=auth_headers(renter),
        json={"booking_id": booking["id"], "payment_card_fingerprint": "card_demo_123"},
    )
    assert payment.status_code == 403


def test_no_show_and_late_return_automation():
    owner, renter, _, car, _ = seed_core()
    client = TestClient(app)
    booking = client.post(
        "/api/bookings",
        headers=auth_headers(renter),
        json={"car_id": car.id, "start_date": date.today().isoformat(), "end_date": (date.today() + timedelta(days=1)).isoformat()},
    ).json()
    no_show = client.post(
        f"/api/enterprise/bookings/{booking['id']}/no-show",
        headers=auth_headers(owner),
        json={"fee_cents": 25000, "reason": "Renter did not arrive", "admin_review_required": True},
    )
    assert no_show.status_code == 201
    assert no_show.json()["fee_cents"] == 25000

    reset_db()
    owner, renter, _, car, _ = seed_core()
    late_booking = client.post(
        "/api/bookings",
        headers=auth_headers(renter),
        json={"car_id": car.id, "start_date": date.today().isoformat(), "end_date": (date.today() + timedelta(days=1)).isoformat()},
    ).json()
    db = TestingSessionLocal()
    booking_row = db.get(Booking, late_booking["id"])
    booking_row.scheduled_return_at = datetime.utcnow() - timedelta(hours=5)
    booking_row.status = BookingStatus.active
    db.commit()
    db.close()
    late = client.patch(f"/api/enterprise/bookings/{late_booking['id']}/late-return/automation", headers=auth_headers(owner))
    assert late.status_code == 200
    assert late.json()["hours_late"] >= 5
    assert late.json()["booking"]["status"] == BookingStatus.late_return.value


def test_admin_impersonation_is_read_only():
    _, renter, admin, _, _ = seed_core()
    client = TestClient(app)
    response = client.post(
        "/api/enterprise/admin/impersonation",
        headers=auth_headers(admin),
        json={"target_user_id": renter.id, "reason": "Debug renter booking visibility"},
    )
    assert response.status_code == 201
    token = response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    assert client.get("/api/auth/me", headers=headers).status_code == 200
    blocked = client.patch("/api/auth/me", headers=headers, json={"full_name": "Should Not Change"})
    assert blocked.status_code == 403
