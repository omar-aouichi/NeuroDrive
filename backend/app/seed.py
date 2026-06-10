from datetime import date, timedelta

from app.core.config import get_settings
from app.core.database import Base, SessionLocal, engine, repair_orphan_table_types
from app.core.security import hash_password
from app.models import (
    Booking,
    BookingStatus,
    Car,
    CertificationStatus,
    CommissionRule,
    Coupon,
    FraudSeverity,
    FraudSignal,
    GeoMarket,
    KycCase,
    KycStatus,
    LegalCertification,
    Payment,
    PaymentStatus,
    Review,
    SupportTicket,
    User,
    UserAccountState,
    UserRole,
    UserTrustProfile,
    VehicleCategory,
    VehicleOperationalProfile,
    VehicleStatus,
    Wallet,
)

OWNER_PASSWORD = "OwnerPass123!"
RENTER_PASSWORD = "RenterPass123!"

CITIES = [
    ("Casablanca", "Casa Voyageurs Mobility Hub", 33.5899, -7.6039),
    ("Rabat", "Agdal Station Smart Lot", 34.0209, -6.8416),
    ("Marrakesh", "Menara Airport Premium Gate", 31.6295, -7.9811),
    ("Tangier", "Tanger Ville Marina Pickup", 35.7595, -5.8340),
    ("Fes", "Fes Medina Rail Forecourt", 34.0181, -5.0078),
    ("Agadir", "Agadir Marina Mobility Desk", 30.4278, -9.5981),
    ("Oujda", "Oujda Angads Airport Lot", 34.6814, -1.9086),
    ("Meknes", "Meknes Central Station", 33.8935, -5.5473),
    ("Tetouan", "Tetouan Smart Parking North", 35.5785, -5.3684),
    ("Essaouira", "Essaouira Coastal Pickup", 31.5085, -9.7595),
    ("Dakhla", "Dakhla Lagoon Travel Hub", 23.6848, -15.9580),
    ("Kenitra", "Kenitra High-Speed Rail Lot", 34.2610, -6.5802),
]

OWNERS = [
    ("owner@neurodrive.local", "Aya Fleetworks", "+212600000001", "Curated electric fleet with airport and city pickup."),
    ("atlas@neurodrive.local", "Atlas Motion", "+212600000011", "Premium SUVs and long-range electric cars for mountain and city travel."),
    ("sahara@neurodrive.local", "Sahara Drive Collective", "+212600000012", "Reliable desert-road vehicles, airport handoffs, and guided pickup support."),
    ("coast@neurodrive.local", "Coastal EV Rentals", "+212600000013", "Efficient EVs and compact city cars across Atlantic destinations."),
    ("imperial@neurodrive.local", "Imperial Fleet Co", "+212600000014", "Business sedans and executive vans for corporate mobility."),
    ("northline@neurodrive.local", "Northline Mobility", "+212600000015", "Northern Morocco fleet with Tangier, Tetouan, and coastal coverage."),
    ("medina@neurodrive.local", "Medina Microfleet", "+212600000016", "Compact automatic cars designed for old-city access and short stays."),
    ("oasis@neurodrive.local", "Oasis Roadcars", "+212600000017", "Hybrid crossovers and family vehicles for long routes."),
    ("peak@neurodrive.local", "Peak Atlas Rentals", "+212600000018", "AWD, mountain-ready vehicles with inspection-backed maintenance."),
    ("swift@neurodrive.local", "Swift Urban Fleet", "+212600000019", "Budget-friendly city cars with instant booking."),
]

RENTERS = [
    ("renter@neurodrive.local", "Youssef Traveler", "+212600000002"),
    ("nadia@neurodrive.local", "Nadia Benali", "+212600000021"),
    ("samir@neurodrive.local", "Samir El Fassi", "+212600000022"),
    ("leila@neurodrive.local", "Leila Mansouri", "+212600000023"),
    ("amina@neurodrive.local", "Amina Idrissi", "+212600000024"),
    ("karim@neurodrive.local", "Karim Haddad", "+212600000025"),
    ("meryem@neurodrive.local", "Meryem Alaoui", "+212600000026"),
    ("anas@neurodrive.local", "Anas Berrada", "+212600000027"),
]

CAR_TEMPLATES = [
    ("Tesla", "Model 3 Long Range", 2025, "electric sedan", 8900, 5, "automatic", True, 96, "Long-range EV with quiet cabin, smart routing, and premium driver assist."),
    ("Hyundai", "Ioniq 6", 2025, "streamliner", 7600, 5, "automatic", True, 92, "Aerodynamic electric sedan with excellent highway comfort."),
    ("BMW", "iX xDrive50", 2026, "electric SUV", 14200, 5, "automatic", True, 89, "Silent high-clearance SUV with panoramic cabin and premium finish."),
    ("Mercedes-Benz", "EQE 350+", 2025, "executive EV", 13800, 5, "automatic", True, 91, "Executive electric sedan for business travel and airport transfers."),
    ("Renault", "Clio E-Tech", 2024, "hybrid compact", 4200, 5, "automatic", False, 77, "Compact hybrid with low fuel use and easy city parking."),
    ("Dacia", "Duster 4x2", 2024, "crossover", 5100, 5, "manual", False, 73, "Practical crossover for city, beach, and mountain day trips."),
    ("Toyota", "RAV4 Hybrid", 2025, "hybrid SUV", 7200, 5, "automatic", False, 84, "Fuel-efficient family SUV with large luggage space."),
    ("Peugeot", "3008 GT", 2024, "compact SUV", 6500, 5, "automatic", False, 81, "Comfortable SUV with digital cockpit and smooth handling."),
    ("Volkswagen", "Golf 8", 2024, "hatchback", 5600, 5, "automatic", False, 79, "Polished hatchback for urban and intercity rentals."),
    ("Kia", "EV6", 2025, "electric crossover", 9800, 5, "automatic", True, 93, "Fast-charging electric crossover with generous cabin space."),
    ("Nissan", "Qashqai e-Power", 2025, "hybrid crossover", 6100, 5, "automatic", False, 82, "Efficient crossover for families and business travelers."),
    ("Citroen", "C4 X", 2024, "comfort sedan", 4900, 5, "automatic", False, 78, "Soft-riding sedan with generous trunk and relaxed highway feel."),
    ("Audi", "Q4 e-tron", 2025, "electric SUV", 11600, 5, "automatic", True, 90, "Premium electric SUV with precise cabin technology."),
    ("Ford", "Tourneo Custom", 2024, "people carrier", 9300, 8, "automatic", False, 76, "Spacious van for groups, events, and airport transfers."),
    ("Jeep", "Compass 4xe", 2025, "plug-in SUV", 8700, 5, "automatic", False, 83, "Plug-in SUV for coastal trips and mountain roads."),
    ("Volvo", "EX30", 2025, "electric compact SUV", 9400, 5, "automatic", True, 94, "Compact electric SUV with strong safety profile."),
]

CAR_PHOTO_URLS = [
    "https://images.unsplash.com/photo-1503376780353-7e6692767b70?auto=format&fit=crop&w=1200&q=80",
    "https://images.unsplash.com/photo-1494976388531-d1058494cdd8?auto=format&fit=crop&w=1200&q=80",
    "https://images.unsplash.com/photo-1511919884226-fd3cad34687c?auto=format&fit=crop&w=1200&q=80",
    "https://images.unsplash.com/photo-1542362567-b07e54358753?auto=format&fit=crop&w=1200&q=80",
    "https://images.unsplash.com/photo-1552519507-da3b142c6e3d?auto=format&fit=crop&w=1200&q=80",
    "https://images.unsplash.com/photo-1549924231-f129b911e442?auto=format&fit=crop&w=1200&q=80",
    "https://images.unsplash.com/photo-1533473359331-0135ef1b58bf?auto=format&fit=crop&w=1200&q=80",
    "https://images.unsplash.com/photo-1532581140115-3e355d1ed1de?auto=format&fit=crop&w=1200&q=80",
    "https://images.unsplash.com/photo-1525609004556-c46c7d6cf023?auto=format&fit=crop&w=1200&q=80",
    "https://images.unsplash.com/photo-1517524008697-84bbe3c3fd98?auto=format&fit=crop&w=1200&q=80",
    "https://images.unsplash.com/photo-1553440569-bcc63803a83d?auto=format&fit=crop&w=1200&q=80",
    "https://images.unsplash.com/photo-1541443131876-44b03de101c5?auto=format&fit=crop&w=1200&q=80",
    "https://images.unsplash.com/photo-1541899481282-d53bffe3c35d?auto=format&fit=crop&w=1200&q=80",
    "https://images.unsplash.com/photo-1503736334956-4c8f8e92946d?auto=format&fit=crop&w=1200&q=80",
    "https://images.unsplash.com/photo-1550355291-bbee04a92027?auto=format&fit=crop&w=1200&q=80",
    "https://images.unsplash.com/photo-1519641471654-76ce0107ad1b?auto=format&fit=crop&w=1200&q=80",
]


def car_image_url(idx: int) -> str:
    return CAR_PHOTO_URLS[idx % len(CAR_PHOTO_URLS)]


REVIEW_COMMENTS = [
    "Pickup was fast, the car was spotless, and the range estimate was exact.",
    "Great motorway comfort and no surprises at checkout.",
    "Owner answered quickly and the vehicle felt very well maintained.",
    "Smooth delivery, clean cabin, and excellent value for the route.",
    "The inspection notes matched the car perfectly. Very professional.",
    "Easy return workflow and the owner was flexible with timing.",
    "Perfect for a family trip with luggage and city parking.",
    "Premium feel, clear instructions, and reliable navigation setup.",
]


def get_or_create_user(db, email: str, full_name: str, phone: str, role: UserRole, password: str, bio: str | None = None) -> User:
    user = db.query(User).filter(User.email == email).first()
    if user:
        user.full_name = full_name
        user.phone = phone
        user.role = role
        if bio:
            user.bio = bio
        return user
    user = User(
        email=email,
        password_hash=hash_password(password),
        full_name=full_name,
        phone=phone,
        role=role,
        bio=bio,
    )
    db.add(user)
    db.flush()
    return user


def ensure_trust_wallet_kyc(db, user: User, risk_score: int = 12) -> None:
    if not db.query(UserTrustProfile).filter(UserTrustProfile.user_id == user.id).first():
        db.add(
            UserTrustProfile(
                user_id=user.id,
                account_state=UserAccountState.active,
                email_verified=True,
                phone_verified=True,
                device_verified=True,
                two_factor_enabled=user.role in {UserRole.owner, UserRole.super_admin},
                risk_score=risk_score,
                risk_level="low" if risk_score < 35 else "medium",
            )
        )
    if not db.query(Wallet).filter(Wallet.user_id == user.id).first():
        db.add(
            Wallet(
                user_id=user.id,
                balance_cents=3500 if user.role == UserRole.renter else 0,
                reward_points=650 if user.role == UserRole.renter else 0,
            )
        )
    if not db.query(KycCase).filter(KycCase.user_id == user.id).first():
        db.add(KycCase(user_id=user.id, status=KycStatus.approved, provider="seed_manual", score=94, notes="Demo verified account"))


def ensure_certification(db, owner: User, idx: int) -> None:
    if owner.certification:
        owner.certification.status = CertificationStatus.verified
        return
    db.add(
        LegalCertification(
            owner_id=owner.id,
            document_name="Commercial Rental Operator License",
            issuing_authority=f"Morocco Mobility Authority {idx + 1}",
            certificate_number=f"ND-OWNER-{idx + 1:04d}",
            file_url="/uploads/demo-certification.pdf",
            status=CertificationStatus.verified,
        )
    )


def ensure_vehicle_profile(db, car: Car, idx: int) -> None:
    existing = db.query(VehicleOperationalProfile).filter(VehicleOperationalProfile.car_id == car.id).first()
    if existing:
        existing.media = {"images": [car.image_url], "videos": [], "tour_360": None}
        return
    db.add(
        VehicleOperationalProfile(
            car_id=car.id,
            trim="Premium" if idx % 3 == 0 else "Comfort" if idx % 3 == 1 else "Signature",
            vin=f"NEURO{car.id:012d}",
            registration_number=f"REG-{car.location_city[:3].upper()}-{car.id}",
            license_plate=f"ND-{1000 + car.id}",
            fuel_type="electric" if car.electric else "hybrid" if "hybrid" in car.category else "gasoline",
            engine_size=None if car.electric else "2.0L",
            horsepower=210 + (idx % 7) * 28,
            mileage=7000 + idx * 850,
            doors=4 if car.seats <= 5 else 5,
            color=["Graphite", "Pearl White", "Midnight Blue", "Silver", "Emerald", "Onyx"][idx % 6],
            features=["adaptive_cruise", "parking_camera", "wireless_charging", "bluetooth", "airport_delivery"],
            safety_features=["blind_spot_monitor", "collision_warning", "lane_assist", "abs"],
            gps_available=True,
            insurance_details={"provider": "NeuroShield", "coverage": "premium", "deductible_cents": 50000},
            maintenance_history=[{"type": "inspection", "status": "passed", "mileage": 6400 + idx * 800}],
            inspection_records=[{"checklist": "72-point", "result": "clear"}],
            rental_rules="No smoking. Return with documented charge/fuel level. Cross-border travel requires approval.",
            pickup_instructions=f"Meet the owner representative at {car.pickup_address}. Digital inspection starts in-app.",
            cancellation_policy="Free cancellation until 24 hours before pickup, then standard fee applies.",
            delivery_options={"airport": True, "hotel": idx % 2 == 0, "radius_km": 18 + idx % 8},
            media={"images": [car.image_url], "videos": [], "tour_360": None},
            tour_url=None,
            instant_booking=idx % 4 != 0,
            dynamic_pricing_enabled=True,
            min_notice_hours=6 + idx % 12,
            buffer_hours=2,
            status=VehicleStatus.active,
        )
    )


def ensure_reviews(db, car: Car, renters: list[User], idx: int) -> None:
    existing = db.query(Review).filter(Review.car_id == car.id).count()
    if existing >= 3:
        return
    for offset in range(3 - existing):
        renter = renters[(idx + offset) % len(renters)]
        start = date.today() - timedelta(days=55 + offset * 9 + idx % 6)
        end = start + timedelta(days=2 + offset)
        booking = Booking(
            car_id=car.id,
            renter_id=renter.id,
            start_date=start,
            end_date=end,
            total_cents=car.daily_rate_cents * ((end - start).days + 1),
            status=BookingStatus.completed,
        )
        db.add(booking)
        db.flush()
        db.add(
            Payment(
                booking_id=booking.id,
                renter_id=renter.id,
                amount_cents=booking.total_cents,
                currency=car.currency.lower(),
                provider="development_mock",
                provider_payment_id=f"seed_paid_{booking.id}",
                status=PaymentStatus.paid,
            )
        )
        db.add(
            Review(
                booking_id=booking.id,
                car_id=car.id,
                reviewer_id=renter.id,
                rating=5 if (idx + offset) % 4 else 4,
                comment=REVIEW_COMMENTS[(idx + offset) % len(REVIEW_COMMENTS)],
            )
        )


def ensure_catalog(db) -> None:
    for city, _, _, _ in CITIES:
        if not db.query(GeoMarket).filter(GeoMarket.country == "Morocco", GeoMarket.city == city).first():
            db.add(GeoMarket(country="Morocco", city=city, active=True))
    categories = [
        ("Electric Sedan", "electric-sedan"),
        ("Electric SUV", "electric-suv"),
        ("Hybrid Compact", "hybrid-compact"),
        ("Compact SUV", "compact-suv"),
        ("People Carrier", "people-carrier"),
        ("Executive EV", "executive-ev"),
        ("Crossover", "crossover"),
    ]
    for name, slug in categories:
        if not db.query(VehicleCategory).filter(VehicleCategory.slug == slug).first():
            db.add(VehicleCategory(name=name, slug=slug, feature_schema={"seats": "number", "transmission": "string", "ev": "boolean"}))


def seed() -> None:
    repair_orphan_table_types()
    Base.metadata.create_all(bind=engine)
    settings = get_settings()
    db = SessionLocal()
    try:
        admin = get_or_create_user(
            db,
            settings.seed_admin_email,
            "NeuroDrive Admin",
            "+212600000000",
            UserRole.super_admin,
            settings.seed_admin_password,
            "Platform operations and safety lead.",
        )
        admin.role = UserRole.super_admin
        ensure_trust_wallet_kyc(db, admin, 5)

        owners = []
        for idx, (email, name, phone, bio) in enumerate(OWNERS):
            owner = get_or_create_user(db, email, name, phone, UserRole.owner, OWNER_PASSWORD, bio)
            ensure_certification(db, owner, idx)
            ensure_trust_wallet_kyc(db, owner, 10 + idx % 9)
            owners.append(owner)

        renters = []
        for idx, (email, name, phone) in enumerate(RENTERS):
            renter = get_or_create_user(db, email, name, phone, UserRole.renter, RENTER_PASSWORD, "Verified renter with clean booking history.")
            ensure_trust_wallet_kyc(db, renter, 9 + idx % 12)
            renters.append(renter)

        ensure_catalog(db)
        db.flush()

        today = date.today()
        all_cars = []
        for idx in range(48):
            owner = owners[idx % len(owners)]
            city, hub, lat, lng = CITIES[idx % len(CITIES)]
            make, model, year, category, rate, seats, transmission, electric, score, description = CAR_TEMPLATES[idx % len(CAR_TEMPLATES)]
            pickup_address = f"{hub} - Bay {idx % 9 + 1}"
            image_url = car_image_url(idx)
            existing = (
                db.query(Car)
                .filter(
                    Car.owner_id == owner.id,
                    Car.make == make,
                    Car.model == model,
                    Car.location_city == city,
                    Car.pickup_address == pickup_address,
                )
                .first()
            )
            car = existing
            if not car:
                car = Car(
                    owner_id=owner.id,
                    make=make,
                    model=model,
                    year=year,
                    category=category,
                    location_city=city,
                    location_country="Morocco",
                    pickup_address=pickup_address,
                    latitude=lat,
                    longitude=lng,
                    daily_rate_cents=rate + (idx % 5) * 350,
                    currency="USD",
                    seats=seats,
                    transmission=transmission,
                    electric=electric,
                    autonomy_score=max(68, min(99, score - idx % 7 + idx % 4)),
                    image_url=image_url,
                    description=description,
                    availability_start=today - timedelta(days=2),
                    availability_end=today + timedelta(days=90 + idx % 45),
                    is_active=True,
                )
                db.add(car)
                db.flush()
            else:
                car.image_url = image_url
                car.is_active = True
                car.availability_start = today - timedelta(days=2)
                car.availability_end = today + timedelta(days=90 + idx % 45)
            ensure_vehicle_profile(db, car, idx)
            all_cars.append(car)

        db.flush()
        for idx, car in enumerate(all_cars):
            ensure_reviews(db, car, renters, idx)

        for code, discount, max_uses in [("NEURO10", 10, 500), ("CASA15", 15, 250), ("EVWEEK", 12, 300), ("ATLAS20", 20, 150)]:
            if not db.query(Coupon).filter(Coupon.code == code).first():
                db.add(Coupon(code=code, discount_type="percent", discount_value=discount, max_redemptions=max_uses))
        if not db.query(CommissionRule).first():
            db.add(CommissionRule(name="Default marketplace commission", percentage_bps=1200, fixed_fee_cents=199, country="Morocco"))
        if not db.query(FraudSignal).first():
            db.add(FraudSignal(user_id=renters[0].id, signal_type="velocity_check", severity=FraudSeverity.low, score=12, description="Demo low-risk renter profile"))
        for idx, renter in enumerate(renters[:4]):
            if not db.query(SupportTicket).filter(SupportTicket.user_id == renter.id).first():
                db.add(
                    SupportTicket(
                        user_id=renter.id,
                        subject=["Airport pickup question", "Invoice request", "Insurance coverage details", "Trip extension help"][idx],
                        category=["booking", "billing", "insurance", "booking"][idx],
                        priority="normal" if idx != 2 else "high",
                        description="Seeded support conversation for operational dashboards.",
                    )
                )

        db.commit()
        print(
            "Seed complete. Demo users: owner@neurodrive.local / renter@neurodrive.local / admin@neurodrive.local. "
            f"Marketplace now has {len(owners)} owners, {len(renters)} renters, {len(all_cars)} seeded cars, and {len(CITIES)} cities."
        )
    finally:
        db.close()


if __name__ == "__main__":
    seed()
