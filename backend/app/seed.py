from datetime import date, datetime, timedelta

from app.core.config import get_settings
from app.core.database import Base, SessionLocal, engine, repair_orphan_table_types
from app.core.security import hash_password
from app.models import (
    AccidentReport,
    AccidentReportStatus,
    AdminAnnouncement,
    AnnouncementTarget,
    BackupStatus,
    BlacklistEntry,
    BlacklistSubjectType,
    Booking,
    BookingExtra,
    BookingRiskAssessment,
    BookingRiskLabel,
    BookingTimelineEvent,
    BookingStatus,
    CancellationPolicy,
    CancellationPolicyType,
    BusinessRentalAccount,
    BusinessRentalEmployee,
    BusinessRentalStatus,
    Car,
    ChargeReviewStatus,
    CertificationStatus,
    DamageClaim,
    DamageClaimStatus,
    DamagePhotoComparison,
    DamagePhotoComparisonStatus,
    DatabaseBackup,
    DemandSignalType,
    DepositStatus,
    DepositTransaction,
    DepositTransactionKind,
    DocumentKind,
    DocumentOcrStatus,
    DocumentOcrVerification,
    EducationArticle,
    EducationAudience,
    DocumentStatus,
    ExportReport,
    ExportReportFormat,
    ExportReportStatus,
    ExtraDriver,
    ExtraDriverStatus,
    ExtraService,
    ExtraServiceType,
    FavoriteCar,
    FleetCompany,
    CommissionExperiment,
    CommissionRule,
    Coupon,
    FraudRuleAction,
    FraudSeverity,
    FraudSignal,
    GeoMarket,
    ImportJobStatus,
    InternalAdminNote,
    KeyHandoverRecord,
    KeyHandoverStatus,
    LongTermRentalRequest,
    LongTermRentalStatus,
    MobileDevice,
    MobilePlatform,
    MobileSession,
    NoShowRecord,
    InsuranceCoverageType,
    InsuranceProduct,
    KycCase,
    KycStatus,
    LegalCertification,
    MaintenanceStatus,
    ModerationQueueItem,
    Notification,
    NotificationChannel,
    OwnerVerificationLevel,
    OwnerPublicProfile,
    OwnerQualityMetric,
    OwnerVerificationProfile,
    Payment,
    PaymentStatus,
    PolicyViolationReport,
    PolicyViolationStatus,
    PolicyViolationType,
    PricingRecommendation,
    ReasonCode,
    ReasonCodeCategory,
    RecentlyViewedCar,
    Review,
    SecurityDeposit,
    SecurityEvent,
    SearchAlert,
    SeasonalDemandSignal,
    SecurityEventSeverity,
    SmartFraudRule,
    SupportTicket,
    RenterTrustBadge,
    RenterTrustLevel,
    TripInspection,
    TripInspectionStatus,
    TripInspectionType,
    User,
    UserAccountState,
    UserReport,
    UserReportStatus,
    UserReportType,
    UserRole,
    UserTrustProfile,
    VehicleCategory,
    VehicleCleanlinessScore,
    VehicleImmobilizationRecord,
    VehicleImmobilizationStatus,
    VehicleImportJob,
    VehicleMaintenanceRecord,
    VehicleOperationalProfile,
    VehicleSafetyChecklist,
    VehicleStatus,
    VehicleUsagePolicy,
    VerificationDocument,
    AvailabilityConflict,
    AdminSimulation,
    BookingHandoverQr,
    CancellationActorType,
    CancellationRecord,
    ContractVersionStatus,
    EmergencyCase,
    EmergencyStatus,
    EmergencyType,
    FeatureFlag,
    FeatureFlagStatus,
    HandoverQrStatus,
    IdentityCheckStatus,
    LostItemReport,
    LostItemStatus,
    NotificationPreference,
    OwnerChecklistItem,
    OwnerPayout,
    OwnerPayoutStatus,
    PlatformHealthSnapshot,
    PriceTransparencySnapshot,
    PrivacyRequest,
    PrivacyRequestStatus,
    RentalContract,
    RentalContractVersion,
    ReplacementOfferStatus,
    SeoLandingPage,
    TermsAcceptance,
    TollFeeReport,
    TrafficFineReport,
    TrafficFineType,
    TripExtensionRequest,
    TripExtensionStatus,
    VehicleCalendarSync,
    VehicleEligibilityRule,
    VehicleIdentityCheck,
    VehiclePlateHistory,
    VehicleQualityScore,
    VehicleReplacementOffer,
    WebhookDelivery,
    WebhookDeliveryStatus,
    WebhookEndpoint,
    Wallet,
)

OWNER_PASSWORD = "OwnerPass123!"
RENTER_PASSWORD = "RenterPass123!"

CITIES = [
    ("Casablanca", "Casa Voyageurs Mobility Hub", 33.5899, -7.6039, "Casablanca Mohammed V", "Casa Voyageurs"),
    ("Rabat", "Agdal Station Smart Lot", 34.0209, -6.8416, "Rabat-Sale", "Rabat Agdal"),
    ("Marrakech", "Menara Airport Premium Gate", 31.6295, -7.9811, "Marrakech Menara", "Marrakech Railway Station"),
    ("Tangier", "Tanger Ville Marina Pickup", 35.7595, -5.8340, "Tangier Ibn Battouta", "Tanger Ville"),
    ("Fes", "Fes Medina Rail Forecourt", 34.0181, -5.0078, "Fes-Sais", "Fes Railway Station"),
    ("Agadir", "Agadir Marina Mobility Desk", 30.4278, -9.5981, "Agadir Al Massira", "Agadir Bus Station"),
    ("Oujda", "Oujda Angads Airport Lot", 34.6814, -1.9086, "Oujda Angads", "Oujda Railway Station"),
    ("Meknes", "Meknes Central Station", 33.8935, -5.5473, None, "Meknes Railway Station"),
    ("Tetouan", "Tetouan Smart Parking North", 35.5785, -5.3684, "Sania Ramel", "Tetouan Bus Station"),
    ("Essaouira", "Essaouira Coastal Pickup", 31.5085, -9.7595, "Essaouira Mogador", "Essaouira Bus Station"),
    ("Dakhla", "Dakhla Lagoon Travel Hub", 23.6848, -15.9580, "Dakhla Airport", "Dakhla Center"),
    ("Kenitra", "Kenitra High-Speed Rail Lot", 34.2610, -6.5802, None, "Kenitra TGV Station"),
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
    for city, _, _, _, airport, station in CITIES:
        market = db.query(GeoMarket).filter(GeoMarket.country == "Morocco", GeoMarket.city == city).first()
        zones = ["center", "airport", "train_station", "hotel_delivery"]
        if market:
            market.airport_name = airport
            market.train_station_name = station
            market.zones_json = zones
            market.languages_json = ["ar", "fr", "en"]
            market.currency = "MAD"
            market.active = True
        else:
            db.add(GeoMarket(country="Morocco", city=city, airport_name=airport, train_station_name=station, zones_json=zones, languages_json=["ar", "fr", "en"], currency="MAD", active=True))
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


def ensure_rental_operations_catalog(db) -> None:
    insurance_products = [
        ("Basic insurance", InsuranceCoverageType.basic, 450, 150000, 5000000, "Third-party liability and standard renter support."),
        ("Premium insurance", InsuranceCoverageType.premium, 950, 75000, 12000000, "Lower deductible, roadside support, glass and tire support."),
        ("Full protection", InsuranceCoverageType.full_protection, 1550, 0, 25000000, "Full protection with zero deductible for covered incidents."),
    ]
    for name, coverage, daily_rate, deductible, limit, terms in insurance_products:
        product = db.query(InsuranceProduct).filter(InsuranceProduct.name == name).first()
        if product:
            product.coverage_type = coverage
            product.daily_rate_cents = daily_rate
            product.currency = "MAD"
            product.deductible_cents = deductible
            product.coverage_limit_cents = limit
            product.terms_text = terms
            product.active = True
        else:
            db.add(
                InsuranceProduct(
                    name=name,
                    coverage_type=coverage,
                    daily_rate_cents=daily_rate,
                    currency="MAD",
                    deductible_cents=deductible,
                    coverage_limit_cents=limit,
                    terms_text=terms,
                    terms_url="/uploads/demo-insurance-terms.pdf",
                    active=True,
                )
            )

    policies = [
        (CancellationPolicyType.flexible, "Flexible", 48, 24, 80, 0, 0),
        (CancellationPolicyType.moderate, "Moderate", 72, 36, 50, 10000, 15000),
        (CancellationPolicyType.strict, "Strict", 120, 72, 30, 20000, 30000),
        (CancellationPolicyType.non_refundable, "Non-refundable", 0, 0, 0, 30000, 100000),
    ]
    for policy_type, name, free_hours, partial_hours, refund_percent, owner_penalty, renter_penalty in policies:
        policy = db.query(CancellationPolicy).filter(CancellationPolicy.policy_type == policy_type).first()
        if policy:
            policy.name = name
            policy.free_cancellation_hours = free_hours
            policy.partial_refund_hours = partial_hours
            policy.partial_refund_percent = refund_percent
            policy.owner_penalty_cents = owner_penalty
            policy.renter_penalty_cents = renter_penalty
            policy.active = True
        else:
            db.add(
                CancellationPolicy(
                    policy_type=policy_type,
                    name=name,
                    free_cancellation_hours=free_hours,
                    partial_refund_hours=partial_hours,
                    partial_refund_percent=refund_percent,
                    owner_penalty_cents=owner_penalty,
                    renter_penalty_cents=renter_penalty,
                )
            )


def ensure_owner_operations(db, owner: User, idx: int) -> None:
    if not db.query(OwnerVerificationProfile).filter(OwnerVerificationProfile.owner_id == owner.id).first():
        level = [OwnerVerificationLevel.verified_owner, OwnerVerificationLevel.trusted_owner, OwnerVerificationLevel.premium_owner, OwnerVerificationLevel.fleet_partner][idx % 4]
        db.add(
            OwnerVerificationProfile(
                owner_id=owner.id,
                level=level,
                completed_bookings=8 + idx * 4,
                average_rating=4.5 + (idx % 4) * 0.1,
                cancellation_rate=1.5 + idx % 3,
                response_time_minutes=18 + idx * 3,
                fraud_reports=0,
            )
        )
    if idx < 5 and not db.query(FleetCompany).filter(FleetCompany.owner_id == owner.id).first():
        db.add(
            FleetCompany(
                owner_id=owner.id,
                company_name=f"{owner.full_name} Agency",
                tax_identifier=f"ICE-{100000 + owner.id}",
                business_license_number=f"BL-MA-{owner.id:04d}",
                branches_json=[{"city": "Casablanca" if idx % 2 else "Tangier", "phone": owner.phone}],
                pickup_offices_json=[{"type": "airport", "hours": "08:00-22:00"}],
            )
        )


def ensure_vehicle_documents_and_maintenance(db, car: Car, idx: int) -> None:
    doc_specs = [
        (DocumentKind.car_registration, 340),
        (DocumentKind.insurance, 45 if idx % 8 else -2),
        (DocumentKind.technical_inspection, 80 if idx % 9 else -1),
    ]
    for kind, days_until_expiry in doc_specs:
        existing = db.query(VerificationDocument).filter(VerificationDocument.car_id == car.id, VerificationDocument.kind == kind).first()
        expires_at = date.today() + timedelta(days=days_until_expiry)
        status = DocumentStatus.expired if days_until_expiry < 0 else DocumentStatus.valid
        if existing:
            existing.status = status
            existing.expires_at = expires_at
        else:
            db.add(
                VerificationDocument(
                    user_id=car.owner_id,
                    car_id=car.id,
                    kind=kind,
                    status=status,
                    file_url="/uploads/demo-vehicle-document.pdf",
                    expires_at=expires_at,
                    metadata_json={"country": "MA", "source": "seed"},
                )
            )
    maintenance_specs = [
        ("oil_change", 30 + idx % 20, 12000 + idx * 10, 45000),
        ("tire_replacement", 70 + idx % 35, 20000 + idx * 12, 120000),
    ]
    for maintenance_type, due_days, mileage_due, cost in maintenance_specs:
        if not db.query(VehicleMaintenanceRecord).filter(VehicleMaintenanceRecord.car_id == car.id, VehicleMaintenanceRecord.maintenance_type == maintenance_type).first():
            db.add(
                VehicleMaintenanceRecord(
                    car_id=car.id,
                    maintenance_type=maintenance_type,
                    status=MaintenanceStatus.scheduled,
                    due_date=date.today() + timedelta(days=due_days),
                    mileage_due=mileage_due,
                    cost_cents=cost,
                    makes_vehicle_unavailable=False,
                    notes="Seeded maintenance reminder for owner fleet dashboard.",
                )
            )



def normalize_seed_value(value: str) -> str:
    return "".join(str(value).strip().lower().split())


def ensure_growth_operations(db, admin: User, owners: list[User], renters: list[User], all_cars: list[Car]) -> None:
    if not owners or not renters or not all_cars:
        return

    reason_codes = [
        ("fraud_suspicion", ReasonCodeCategory.user, "User suspended: fraud suspicion"),
        ("invalid_document", ReasonCodeCategory.vehicle, "Vehicle rejected: invalid document"),
        ("owner_cancellation", ReasonCodeCategory.refund, "Refund approved: owner cancellation"),
        ("abusive_content", ReasonCodeCategory.review, "Review removed: abusive content"),
        ("damage_review", ReasonCodeCategory.damage, "Damage claim requires admin review"),
        ("deposit_charge", ReasonCodeCategory.deposit, "Deposit charge approved by admin"),
    ]
    for code, category, label in reason_codes:
        existing = db.query(ReasonCode).filter(ReasonCode.code == code).first()
        if existing:
            existing.category = category
            existing.label = label
            existing.active = True
        else:
            db.add(ReasonCode(code=code, category=category, label=label, required=True, active=True))

    blacklist_specs = [
        (BlacklistSubjectType.license_plate, "ND-BLOCK-404", "Vehicle previously removed after insurance fraud."),
        (BlacklistSubjectType.vin, "WVWBLACKLISTVIN0001", "VIN reported by another rental network."),
        (BlacklistSubjectType.phone, "+212600009999", "Repeated fake pickup attempts."),
        (BlacklistSubjectType.email, "blocked@demo.local", "Chargeback and identity abuse."),
        (BlacklistSubjectType.payment_card, "4242********0000", "Payment card blocked after disputes."),
    ]
    for subject_type, value, reason in blacklist_specs:
        normalized = normalize_seed_value(value)
        if not db.query(BlacklistEntry).filter(BlacklistEntry.subject_type == subject_type, BlacklistEntry.normalized_value == normalized).first():
            db.add(BlacklistEntry(subject_type=subject_type, value=value, normalized_value=normalized, reason=reason, created_by=admin.id))

    for idx, owner in enumerate(owners[:4]):
        car = next((item for item in all_cars if item.owner_id == owner.id), all_cars[idx])
        extras = [
            ("Child seat", ExtraServiceType.child_seat, 5000, 2, "Subject to owner confirmation at pickup."),
            ("Airport delivery", ExtraServiceType.airport_delivery, 18000, 1, "Available at major Moroccan airports."),
            ("Wi-Fi hotspot", ExtraServiceType.wifi_hotspot, 7000, 3, "Includes 4G data package for the rental period."),
        ]
        for name, service_type, price, quantity, rules in extras:
            if not db.query(ExtraService).filter(ExtraService.owner_id == owner.id, ExtraService.name == name, ExtraService.car_id == car.id).first():
                db.add(ExtraService(owner_id=owner.id, car_id=car.id, name=name, service_type=service_type, price_cents=price, currency="MAD", quantity=quantity, rules=rules))

    if not db.query(BusinessRentalAccount).filter(BusinessRentalAccount.company_name == "Qabila Corporate Mobility").first():
        account = BusinessRentalAccount(
            company_name="Qabila Corporate Mobility",
            tax_identifier="ICE-002345678900001",
            billing_email="finance@qabila.example",
            monthly_invoice=True,
            corporate_discount_bps=1200,
            status=BusinessRentalStatus.approved,
            approved_by=admin.id,
            approved_at=datetime.utcnow(),
        )
        db.add(account)
        db.flush()
        db.add(BusinessRentalEmployee(account_id=account.id, user_id=renters[0].id, role_name="travel_manager"))

    demo_booking = db.query(Booking).filter(Booking.car_id == all_cars[0].id, Booking.renter_id == renters[0].id).first()
    if demo_booking:
        demo_booking.mileage_limit_km_per_day = demo_booking.mileage_limit_km_per_day or 300
        demo_booking.extra_mileage_rate_cents = demo_booking.extra_mileage_rate_cents or 200
        demo_booking.scheduled_return_at = demo_booking.scheduled_return_at or datetime.combine(demo_booking.end_date, datetime.min.time())
        timeline = [
            ("booking.created", "Booking created"),
            ("payment.succeeded", "Payment completed"),
            ("owner.approved", "Owner approved booking"),
            ("contract.signed", "Contract signed"),
            ("pickup.inspection", "Pickup inspection completed"),
            ("trip.started", "Trip started"),
            ("return.inspection", "Return inspection completed"),
            ("deposit.released", "Deposit released"),
        ]
        for event_type, title in timeline:
            if not db.query(BookingTimelineEvent).filter(BookingTimelineEvent.booking_id == demo_booking.id, BookingTimelineEvent.event_type == event_type).first():
                db.add(BookingTimelineEvent(booking_id=demo_booking.id, event_type=event_type, title=title, actor_id=renters[0].id))
        service = db.query(ExtraService).filter(ExtraService.owner_id == all_cars[0].owner_id).first()
        if service and not db.query(BookingExtra).filter(BookingExtra.booking_id == demo_booking.id, BookingExtra.extra_service_id == service.id).first():
            db.add(BookingExtra(booking_id=demo_booking.id, extra_service_id=service.id, quantity=1, total_cents=service.price_cents))
        if not db.query(ExtraDriver).filter(ExtraDriver.booking_id == demo_booking.id).first():
            db.add(
                ExtraDriver(
                    booking_id=demo_booking.id,
                    renter_id=renters[0].id,
                    full_name="Omar Co-Driver",
                    license_document_url="/uploads/demo-extra-driver-license.pdf",
                    kyc_status=KycStatus.approved,
                    fee_cents=7500,
                    owner_approved=True,
                    insurance_validated=True,
                    status=ExtraDriverStatus.approved,
                )
            )

    no_show_booking = db.query(Booking).filter(Booking.renter_id == renters[1].id, Booking.status == BookingStatus.no_show).first()
    if not no_show_booking:
        car = all_cars[2]
        base_total = car.daily_rate_cents * 2
        no_show_booking = Booking(
            car_id=car.id,
            renter_id=renters[1].id,
            start_date=date.today() - timedelta(days=4),
            end_date=date.today() - timedelta(days=3),
            base_total_cents=base_total,
            extra_fee_cents=30000,
            no_show_fee_cents=30000,
            total_cents=base_total + 30000,
            deposit_cents=250000,
            status=BookingStatus.no_show,
        )
        db.add(no_show_booking)
        db.flush()
        db.add(NoShowRecord(booking_id=no_show_booking.id, renter_id=renters[1].id, owner_id=car.owner_id, fee_cents=30000, marked_by=car.owner_id, reason="Renter did not arrive at airport pickup desk."))
        db.add(BookingTimelineEvent(booking_id=no_show_booking.id, event_type="renter.no_show", title="Renter marked no-show", actor_id=car.owner_id, metadata_json={"fee_cents": 30000}))

    late_booking = db.query(Booking).filter(Booking.renter_id == renters[2].id, Booking.status == BookingStatus.late_return).first()
    if not late_booking:
        car = all_cars[3]
        base_total = car.daily_rate_cents * 3
        late_booking = Booking(
            car_id=car.id,
            renter_id=renters[2].id,
            start_date=date.today() - timedelta(days=5),
            end_date=date.today() - timedelta(days=2),
            scheduled_return_at=datetime.utcnow() - timedelta(hours=9),
            base_total_cents=base_total,
            extra_fee_cents=45000,
            late_return_fee_cents=45000,
            total_cents=base_total + 45000,
            deposit_cents=300000,
            status=BookingStatus.late_return,
            blocked_until_resolved=True,
        )
        db.add(late_booking)
        db.flush()
        db.add(BookingTimelineEvent(booking_id=late_booking.id, event_type="return.late", title="Late return automation triggered", actor_id=car.owner_id, metadata_json={"hours_late": 9, "fee_cents": 45000}))
        trust = db.query(UserTrustProfile).filter(UserTrustProfile.user_id == renters[2].id).first()
        if trust:
            trust.risk_score = max(trust.risk_score, 68)
            trust.risk_level = "medium"

    demand_specs = [
        ("Marrakech", DemandSignalType.summer_holiday, 88, 1.25, "Summer holidays and airport arrivals"),
        ("Tangier", DemandSignalType.eid, 92, 1.35, "Eid family travel peak"),
        ("Casablanca", DemandSignalType.airport_peak, 78, 1.18, "Mohammed V airport business demand"),
        ("Rabat", DemandSignalType.weekend, 64, 1.1, "Weekend city trips"),
    ]
    for city, signal_type, index, multiplier, reason in demand_specs:
        if not db.query(SeasonalDemandSignal).filter(SeasonalDemandSignal.city == city, SeasonalDemandSignal.signal_type == signal_type).first():
            db.add(SeasonalDemandSignal(city=city, start_date=date.today(), end_date=date.today() + timedelta(days=30), signal_type=signal_type, demand_index=index, price_multiplier=multiplier, reason=reason))

    for car in all_cars[:8]:
        if not db.query(PricingRecommendation).filter(PricingRecommendation.car_id == car.id, PricingRecommendation.recommendation_type == "seed_smart_pricing").first():
            db.add(
                PricingRecommendation(
                    car_id=car.id,
                    owner_id=car.owner_id,
                    recommendation_type="seed_smart_pricing",
                    message="Increase price by 15% this weekend; similar cars with airport delivery are converting faster.",
                    suggested_delta_percent=15,
                    confidence=82,
                    metadata_json={"city": car.location_city, "signal": "weekend_airport_demand"},
                )
            )

    if not db.query(AvailabilityConflict).first():
        db.add(AvailabilityConflict(car_id=all_cars[0].id, booking_id=demo_booking.id if demo_booking else None, conflict_type="open_damage_claim", severity="medium", description="Demo unresolved damage claim keeps this vehicle in review."))

    for owner in owners[:6]:
        if not db.query(OwnerQualityMetric).filter(OwnerQualityMetric.owner_id == owner.id).first():
            db.add(OwnerQualityMetric(owner_id=owner.id, average_response_time_minutes=18 + owner.id % 30, booking_approval_time_minutes=35 + owner.id % 45, cancellation_rate=1.5 + owner.id % 4, acceptance_rate=94 - owner.id % 8, completed_trips=12 + owner.id % 40, dispute_rate=0.8 + owner.id % 3))
        if not db.query(OwnerPublicProfile).filter(OwnerPublicProfile.owner_id == owner.id).first():
            slug = owner.full_name.lower().replace(" ", "-").replace(".", "")
            db.add(OwnerPublicProfile(owner_id=owner.id, slug=slug, headline="Verified Moroccan fleet partner with airport pickup.", verification_badge="trusted_owner"))

    for idx, renter in enumerate(renters[:6]):
        if not db.query(RenterTrustBadge).filter(RenterTrustBadge.renter_id == renter.id).first():
            level = [RenterTrustLevel.verified_renter, RenterTrustLevel.trusted_renter, RenterTrustLevel.premium_renter][idx % 3]
            db.add(RenterTrustBadge(renter_id=renter.id, level=level, completed_bookings=4 + idx * 3, damage_claims=0 if idx < 4 else 1, late_returns=1 if idx == 2 else 0, payment_issues=0, document_verified=True))

    if not db.query(SearchAlert).filter(SearchAlert.user_id == renters[0].id, SearchAlert.name == "Tangier automatic under 400 MAD").first():
        db.add(SearchAlert(user_id=renters[0].id, name="Tangier automatic under 400 MAD", filters_json={"city": "Tangier", "transmission": "automatic", "max_price_cents": 40000}, email_enabled=True, push_enabled=True, price_drop_alert=True, availability_alert=True))

    if not db.query(LongTermRentalRequest).filter(LongTermRentalRequest.renter_id == renters[3].id, LongTermRentalRequest.car_id == all_cars[4].id).first():
        db.add(LongTermRentalRequest(renter_id=renters[3].id, car_id=all_cars[4].id, weekly_discount_bps=900, monthly_discount_bps=2100, long_term_deposit_cents=450000, maintenance_check_interval_days=30, status=LongTermRentalStatus.requested))

    report_specs = [("bookings", ExportReportFormat.csv), ("taxes", ExportReportFormat.pdf), ("damage_claims", ExportReportFormat.csv)]
    for report_type, fmt in report_specs:
        if not db.query(ExportReport).filter(ExportReport.report_type == report_type, ExportReport.format == fmt).first():
            db.add(ExportReport(report_type=report_type, format=fmt, status=ExportReportStatus.ready, requested_by=admin.id, params_json={"seed": True}, file_url=f"/uploads/reports/{report_type}-demo.{fmt.value}", completed_at=datetime.utcnow()))

    endpoint = db.query(WebhookEndpoint).filter(WebhookEndpoint.url == "https://partners.example.test/neurodrive/webhooks").first()
    if not endpoint:
        endpoint = WebhookEndpoint(url="https://partners.example.test/neurodrive/webhooks", secret="demo-secret", events=["booking.created", "payment.succeeded", "vehicle.approved", "payout.sent"], active=True, created_by=admin.id)
        db.add(endpoint)
        db.flush()
    if not db.query(WebhookDelivery).filter(WebhookDelivery.endpoint_id == endpoint.id).first():
        db.add(WebhookDelivery(endpoint_id=endpoint.id, event_type="booking.created", payload_json={"booking_id": demo_booking.id if demo_booking else None, "seed": True}, status=WebhookDeliveryStatus.delivered, attempts=1, response_code=200, delivered_at=datetime.utcnow()))

    device = db.query(MobileDevice).filter(MobileDevice.user_id == renters[0].id, MobileDevice.device_token == "demo-device-token-web").first()
    if not device:
        device = MobileDevice(user_id=renters[0].id, platform=MobilePlatform.web, device_token="demo-device-token-web", device_name="Qabila Demo Browser", app_version="1.0.0", push_enabled=True)
        db.add(device)
        db.flush()
    if not db.query(MobileSession).filter(MobileSession.user_id == renters[0].id, MobileSession.device_id == device.id, MobileSession.api_version == "v1").first():
        db.add(MobileSession(user_id=renters[0].id, device_id=device.id, api_version="v1", app_version="1.0.0"))


def ensure_deep_platform_operations(db, admin: User, owners: list[User], renters: list[User], all_cars: list[Car]) -> None:
    if not owners or not renters or len(all_cars) < 3:
        return
    renter = renters[0]
    owner = owners[0]
    car = all_cars[0]
    booking = db.query(Booking).filter(Booking.car_id == car.id, Booking.renter_id == renter.id).first()
    if not booking:
        booking = Booking(
            car_id=car.id,
            renter_id=renter.id,
            start_date=date.today() + timedelta(days=3),
            end_date=date.today() + timedelta(days=5),
            base_total_cents=car.daily_rate_cents * 3,
            total_cents=car.daily_rate_cents * 3,
            deposit_cents=250000,
            status=BookingStatus.confirmed,
        )
        db.add(booking)
        db.flush()
    contract = db.query(RentalContract).filter(RentalContract.booking_id == booking.id).first()
    if not contract:
        contract = RentalContract(booking_id=booking.id, pdf_url=f"/uploads/contracts/booking-{booking.id}.pdf", content_json={"seed": True, "booking_id": booking.id})
        db.add(contract)
        db.flush()
    if not db.query(BookingHandoverQr).filter(BookingHandoverQr.booking_id == booking.id).first():
        db.add(BookingHandoverQr(booking_id=booking.id, token=f"seed-handover-{booking.id}", qr_payload={"booking_id": booking.id, "seed": True}, status=HandoverQrStatus.generated, generated_by=car.owner_id, contract_id=contract.id, expires_at=datetime.utcnow() + timedelta(hours=2)))
    if not db.query(RentalContractVersion).filter(RentalContractVersion.booking_id == booking.id).first():
        db.add(RentalContractVersion(contract_id=contract.id, booking_id=booking.id, version_number=1, status=ContractVersionStatus.signed, pdf_url=f"/uploads/contracts/booking-{booking.id}-v1.pdf", content_json=contract.content_json or {}, owner_signature="Seed Owner", renter_signature="Seed Renter", signed_by_owner_at=datetime.utcnow(), signed_by_renter_at=datetime.utcnow(), ip_address="127.0.0.1", created_by=admin.id))
    profile = db.query(VehicleOperationalProfile).filter(VehicleOperationalProfile.car_id == car.id).first()
    if profile and not db.query(VehicleIdentityCheck).filter(VehicleIdentityCheck.car_id == car.id).first():
        db.add(VehicleIdentityCheck(car_id=car.id, vin=profile.vin, license_plate=profile.license_plate, duplicate_vin_count=0, duplicate_plate_count=0, suspicious=False, status=IdentityCheckStatus.clear))
        db.add(VehiclePlateHistory(car_id=car.id, old_license_plate=None, new_license_plate=profile.license_plate or f"ND-{car.id}", changed_by=car.owner_id, reason="Initial seeded plate"))
    if not db.query(CancellationRecord).first():
        db.add(CancellationRecord(booking_id=booking.id, actor_id=car.owner_id, actor_type=CancellationActorType.owner, reason="Seed owner cancellation penalty scenario", refund_cents=booking.total_cents, penalty_cents=25000, compensation_coupon_code="OWNERCXL-DEMO", owner_ranking_delta=-8))
    if not db.query(TripExtensionRequest).filter(TripExtensionRequest.booking_id == booking.id).first():
        db.add(TripExtensionRequest(booking_id=booking.id, requested_by=renter.id, requested_end_date=booking.end_date + timedelta(days=2), status=TripExtensionStatus.requested, extra_days=2, extra_price_cents=car.daily_rate_cents * 2))
    if not db.query(EmergencyCase).filter(EmergencyCase.booking_id == booking.id).first():
        ticket = SupportTicket(user_id=renter.id, subject="Seed roadside emergency", category="emergency", priority="high", status=TicketStatus.escalated, description="Demo tire problem during active trip.")
        db.add(ticket)
        db.flush()
        db.add(EmergencyCase(booking_id=booking.id, renter_id=renter.id, emergency_type=EmergencyType.tire_problem, status=EmergencyStatus.admin_notified, latitude=35.7595, longitude=-5.8340, instructions="Move safely, document the tire, and wait for support.", support_ticket_id=ticket.id))
    if not db.query(LostItemReport).filter(LostItemReport.booking_id == booking.id).first():
        db.add(LostItemReport(booking_id=booking.id, reported_by=renter.id, owner_id=car.owner_id, renter_id=renter.id, item_name="Sunglasses", description="Black sunglasses left in glovebox", status=LostItemStatus.reported, delivery_fee_cents=3000))
    if not db.query(VehicleReplacementOffer).filter(VehicleReplacementOffer.booking_id == booking.id).first():
        replacement = all_cars[1]
        db.add(VehicleReplacementOffer(booking_id=booking.id, original_car_id=car.id, replacement_car_id=replacement.id, proposed_by=car.owner_id, status=ReplacementOfferStatus.proposed, price_difference_cents=replacement.daily_rate_cents - car.daily_rate_cents))
    if not db.query(PriceTransparencySnapshot).filter(PriceTransparencySnapshot.booking_id == booking.id).first():
        db.add(PriceTransparencySnapshot(booking_id=booking.id, daily_rate_cents=car.daily_rate_cents, days=3, insurance_cents=0, delivery_fee_cents=0, service_fee_cents=1500, tax_cents=300, deposit_cents=booking.deposit_cents, total_pay_now_cents=booking.total_cents + 1800))
    if not db.query(VehicleCalendarSync).filter(VehicleCalendarSync.car_id == car.id).first():
        db.add(VehicleCalendarSync(car_id=car.id, owner_id=car.owner_id, provider="ical", export_url=f"/api/enterprise/owner/vehicles/{car.id}/calendar.ics", external_calendar_url="https://calendar.example/seed.ics", last_synced_at=datetime.utcnow()))
    checklist = [("photos", "Upload at least 6 photos"), ("insurance", "Add insurance document"), ("registration", "Add registration document"), ("availability", "Set availability"), ("pickup_location", "Set pickup location"), ("pricing", "Add pricing"), ("cancellation_policy", "Add cancellation policy"), ("approval", "Submit for approval")]
    for key, label in checklist:
        if not db.query(OwnerChecklistItem).filter(OwnerChecklistItem.car_id == car.id, OwnerChecklistItem.key == key).first():
            db.add(OwnerChecklistItem(car_id=car.id, owner_id=car.owner_id, key=key, label=label, completed=key in {"availability", "pickup_location", "pricing"}, completed_at=datetime.utcnow() if key in {"availability", "pickup_location", "pricing"} else None))
    if not db.query(VehicleQualityScore).filter(VehicleQualityScore.car_id == car.id).first():
        db.add(VehicleQualityScore(car_id=car.id, score=82, photo_score=70, description_score=85, document_score=90, owner_score=88, price_score=76, cancellation_score=92, completed_trip_score=72))
    if not db.query(VehicleEligibilityRule).filter(VehicleEligibilityRule.category == "executive EV").first():
        db.add(VehicleEligibilityRule(category="executive EV", min_account_age_days=14, min_completed_bookings=1, min_trust_score=55, required_license_type="B", higher_deposit_bps=1500))
    if not db.query(OwnerPayout).filter(OwnerPayout.booking_id == booking.id).first():
        db.add(OwnerPayout(booking_id=booking.id, owner_id=car.owner_id, amount_cents=int(booking.total_cents * 0.88), currency="MAD", status=OwnerPayoutStatus.pending, scheduled_at=datetime.utcnow() + timedelta(hours=24)))
    if not db.query(PlatformHealthSnapshot).first():
        db.add(PlatformHealthSnapshot(api_status="ok", database_status="ok", payment_provider_status="development_mock", queue_worker_status="demo", email_sms_status="demo", failed_jobs=0, slow_endpoints=[], error_rate_percent=0.2))
    flags = [("ai_pricing", "Enable AI pricing"), ("mock_payments", "Allow mock payments"), ("moroccan_market", "Moroccan market mode"), ("wallet", "Wallet"), ("referrals", "Referral program"), ("maintenance", "Maintenance module")]
    for key, label in flags:
        if not db.query(FeatureFlag).filter(FeatureFlag.key == key).first():
            db.add(FeatureFlag(key=key, label=label, status=FeatureFlagStatus.enabled, updated_by=admin.id))
    if not db.query(TermsAcceptance).filter(TermsAcceptance.user_id == renter.id).first():
        db.add(TermsAcceptance(user_id=renter.id, terms_version="2026-06", ip_address="127.0.0.1", user_agent="seed"))
    if not db.query(PrivacyRequest).filter(PrivacyRequest.user_id == renter.id).first():
        db.add(PrivacyRequest(user_id=renter.id, request_type="download_my_data", status=PrivacyRequestStatus.completed, export_url=f"/uploads/privacy/user-{renter.id}-data.json", completed_at=datetime.utcnow()))
    if not db.query(NotificationPreference).filter(NotificationPreference.user_id == renter.id).first():
        db.add(NotificationPreference(user_id=renter.id, email_enabled=True, sms_enabled=True, push_enabled=True, marketing_enabled=False))
    if not db.query(AdminSimulation).first():
        db.add(AdminSimulation(created_by=admin.id, scenario_name="Commission 15% scenario", inputs_json={"commission_bps": 1500, "demand_delta_percent": 20, "added_cars": 50}, results_json={"projected_revenue_cents": 2500000, "projected_commission_cents": 375000}))
    seo_pages = [
        ("car-rental-tangier", "Car rental in Tangier", "Tangier", None, "Tangier Ibn Battouta"),
        ("car-rental-casablanca", "Car rental in Casablanca", "Casablanca", None, "Casablanca Mohammed V"),
        ("suv-rental-marrakech", "SUV rental in Marrakech", "Marrakech", "SUV", "Marrakech Menara"),
        ("airport-car-rental-rabat", "Airport car rental in Rabat", "Rabat", None, "Rabat-Sale"),
        ("luxury-car-rental-morocco", "Luxury car rental in Morocco", None, "luxury", None),
    ]
    for slug, title, city, category, airport in seo_pages:
        if not db.query(SeoLandingPage).filter(SeoLandingPage.slug == slug).first():
            db.add(SeoLandingPage(slug=slug, title=title, city=city, category=category, airport_name=airport, meta_description=f"{title} with verified owners and MAD pricing.", hero_copy=f"Find verified vehicles for {title.lower()} with inspection-backed rentals, insurance, and local pickup."))


def ensure_safety_ai_operations(db, admin: User, owners: list[User], renters: list[User], all_cars: list[Car]) -> None:
    if not owners or not renters or not all_cars:
        return
    owner = owners[0]
    renter = renters[0]
    car = all_cars[0]
    booking = db.query(Booking).filter(Booking.car_id == car.id, Booking.renter_id == renter.id).first()
    if not booking:
        booking = Booking(car_id=car.id, renter_id=renter.id, start_date=date.today() + timedelta(days=2), end_date=date.today() + timedelta(days=4), base_total_cents=car.daily_rate_cents * 3, total_cents=car.daily_rate_cents * 3, deposit_cents=250000, status=BookingStatus.confirmed)
        db.add(booking)
        db.flush()

    pickup = db.query(TripInspection).filter(TripInspection.booking_id == booking.id, TripInspection.inspection_type == TripInspectionType.pickup).first()
    returned = db.query(TripInspection).filter(TripInspection.booking_id == booking.id, TripInspection.inspection_type == TripInspectionType.return_).first()
    if not db.query(DamagePhotoComparison).filter(DamagePhotoComparison.booking_id == booking.id).first():
        db.add(DamagePhotoComparison(booking_id=booking.id, pickup_inspection_id=pickup.id if pickup else None, return_inspection_id=returned.id if returned else None, before_photo_urls=["/uploads/demo-pickup-front.jpg", "/uploads/demo-pickup-rear.jpg"], after_photo_urls=["/uploads/demo-return-front.jpg", "/uploads/demo-return-scratch.jpg"], ai_findings_json={"summary": "New rear bumper scratch candidate", "confidence": 86, "side_by_side": True}, new_scratches_count=1, new_dents_count=0, new_damage_detected=True, owner_confirmed=True, renter_disputed=True, status=DamagePhotoComparisonStatus.admin_review, admin_review_notes="Seeded side-by-side comparison for admin review."))

    document = db.query(VerificationDocument).filter(VerificationDocument.user_id == renter.id).first()
    if not document:
        document = VerificationDocument(user_id=renter.id, kind=DocumentKind.cin, status=DocumentStatus.pending_review, file_url="/uploads/demo-cin.jpg", external_reference="CIN-DEMO-001", expires_at=date.today() + timedelta(days=720))
        db.add(document)
        db.flush()
    if not db.query(DocumentOcrVerification).filter(DocumentOcrVerification.document_id == document.id).first():
        db.add(DocumentOcrVerification(document_id=document.id, extracted_name=renter.full_name, extracted_license_number="B-452901", extracted_expiration_date=date.today() + timedelta(days=720), blurry_document=False, fake_document_suspected=False, reused_document_suspected=False, confidence_score=92, autofill_profile_json={"full_name": renter.full_name, "document_type": document.kind.value}, raw_ocr_json={"provider": "demo_ocr", "fields": ["name", "license", "expiration"]}, status=DocumentOcrStatus.extracted))

    if not db.query(KeyHandoverRecord).filter(KeyHandoverRecord.booking_id == booking.id).first():
        db.add(KeyHandoverRecord(booking_id=booking.id, owner_confirmed_by=owner.id, owner_confirmed_at=datetime.utcnow() - timedelta(hours=3), renter_confirmed_by=renter.id, renter_confirmed_at=datetime.utcnow() - timedelta(hours=2), returned_confirmed_by=owner.id, returned_confirmed_at=datetime.utcnow(), lost_key_reported=False, lost_key_fee_cents=0, spare_key_status="available", status=KeyHandoverStatus.key_returned, notes="Seed key handover completed."))

    if not db.query(VehicleCleanlinessScore).filter(VehicleCleanlinessScore.booking_id == booking.id).first():
        db.add(VehicleCleanlinessScore(booking_id=booking.id, inspection_id=returned.id if returned else None, interior_score=3, exterior_score=4, smell_or_smoke_report="Light smoke smell reported after return", trash_left=True, photo_urls=["/uploads/demo-cleanliness-seat.jpg"], cleaning_fee_requested_cents=35000, owner_photo_proof_urls=["/uploads/demo-cleaning-proof.jpg"], admin_approved=False, status=PolicyViolationStatus.admin_review))

    if not db.query(VehicleUsagePolicy).filter(VehicleUsagePolicy.car_id == car.id).first():
        db.add(VehicleUsagePolicy(car_id=car.id, smoking_allowed=False, pets_allowed=False, cleaning_penalty_cents=50000, violation_fee_cents=75000, notes="No smoking, no pets, return same cleanliness level.", updated_by=owner.id))

    if not db.query(PolicyViolationReport).filter(PolicyViolationReport.booking_id == booking.id).first():
        db.add(PolicyViolationReport(booking_id=booking.id, car_id=car.id, reporter_id=owner.id, violation_type=PolicyViolationType.smoking, evidence_urls=["/uploads/demo-smoke-proof.jpg"], requested_fee_cents=50000, renter_response="Renter disputes smoking and requests admin review.", status=PolicyViolationStatus.admin_review))

    if not db.query(TrafficFineReport).filter(TrafficFineReport.booking_id == booking.id).first():
        db.add(TrafficFineReport(booking_id=booking.id, fine_type=TrafficFineType.speeding_ticket, fine_date=datetime.utcnow() - timedelta(days=1), amount_cents=30000, proof_urls=["/uploads/demo-speed-ticket.pdf"], renter_charged=False, renter_disputed=False, status=ChargeReviewStatus.pending_admin_review, payment_status=PaymentStatus.pending))

    if not db.query(TollFeeReport).filter(TollFeeReport.booking_id == booking.id).first():
        db.add(TollFeeReport(booking_id=booking.id, amount_cents=7800, route_label="Casablanca Mohammed V to Marrakech", proof_urls=["/uploads/demo-toll-receipt.jpg"], disputed=False, admin_review_required=False, status=ChargeReviewStatus.approved, payment_status=PaymentStatus.pending))

    accident_car = all_cars[2] if len(all_cars) > 2 else car
    accident_booking = db.query(Booking).filter(Booking.car_id == accident_car.id, Booking.renter_id == renters[min(1, len(renters) - 1)].id).first()
    if not accident_booking:
        accident_booking = Booking(car_id=accident_car.id, renter_id=renters[min(1, len(renters) - 1)].id, start_date=date.today() - timedelta(days=2), end_date=date.today() + timedelta(days=1), base_total_cents=accident_car.daily_rate_cents * 4, total_cents=accident_car.daily_rate_cents * 4, deposit_cents=350000, status=BookingStatus.active)
        db.add(accident_booking)
        db.flush()
    if not db.query(AccidentReport).filter(AccidentReport.booking_id == accident_booking.id).first():
        db.add(AccidentReport(booking_id=accident_booking.id, reporter_id=accident_booking.renter_id, description="Minor front bumper accident reported with police document uploaded.", photo_urls=["/uploads/demo-accident-front.jpg"], police_report_url="/uploads/demo-police-report.pdf", insurance_report_url="/uploads/demo-insurance-report.pdf", emergency_contact="+212600000111", insurance_claim_id=f"INS-SEED-{accident_booking.id}", vehicle_marked_unavailable=True, status=AccidentReportStatus.insurance_claim_created))
        accident_car.is_active = False
    if not db.query(VehicleImmobilizationRecord).filter(VehicleImmobilizationRecord.car_id == accident_car.id).first():
        db.add(VehicleImmobilizationRecord(car_id=accident_car.id, status=VehicleImmobilizationStatus.accident_reported, active=True, reason="Seed accident report keeps vehicle unavailable until inspection.", started_by=admin.id))

    fraud_rules = [
        ("New account high value booking", {"account_age_hours_lt": 24, "car_price_cents_gte": 120000}, FraudRuleAction.require_manual_review),
        ("Repeated deposit failures", {"deposit_failures_gte": 2}, FraudRuleAction.block_booking),
        ("Shared phone number", {"phone_account_count_gte": 3}, FraudRuleAction.flag_user),
        ("Duplicate license plate", {"duplicate_license_plate": True}, FraudRuleAction.flag_owner),
    ]
    for name, conditions, action in fraud_rules:
        if not db.query(SmartFraudRule).filter(SmartFraudRule.name == name).first():
            db.add(SmartFraudRule(name=name, conditions_json=conditions, action=action, active=True, created_by=admin.id))

    if not db.query(InternalAdminNote).filter(InternalAdminNote.entity_type == "user", InternalAdminNote.entity_id == str(renter.id)).first():
        db.add(InternalAdminNote(entity_type="user", entity_id=str(renter.id), note="User uploaded clear CIN after one blurry attempt. Monitor next high-value booking.", created_by=admin.id, private=True))

    if not db.query(UserReport).filter(UserReport.reporter_id == renter.id).first():
        db.add(UserReport(reporter_id=renter.id, reported_user_id=owner.id, booking_id=booking.id, report_type=UserReportType.unsafe_vehicle, description="Renter reported tire pressure warning at pickup.", evidence_urls=["/uploads/demo-warning-light.jpg"], status=UserReportStatus.investigating, admin_notes="Ask owner for maintenance proof."))

    if not db.query(VehicleSafetyChecklist).filter(VehicleSafetyChecklist.car_id == car.id).first():
        db.add(VehicleSafetyChecklist(car_id=car.id, brakes=True, lights=True, tires=True, seat_belts=True, air_conditioning=True, engine_warning_lights=False, spare_tire=True, documents=True, insurance=True, completed_by=owner.id, completed_at=datetime.utcnow(), notes="Admin-ready safety checklist."))

    if not db.query(BookingRiskAssessment).filter(BookingRiskAssessment.booking_id == booking.id).first():
        db.add(BookingRiskAssessment(booking_id=booking.id, risk_label=BookingRiskLabel.medium_risk, score=42, factors_json={"kyc_confidence": 92, "previous_disputes": 0, "trip_duration_days": 3, "car_value": "standard"}, manual_review_required=False))

    education = [
        (EducationAudience.owner, "owner-good-car-photos", "How to take good car photos", "Photos", "Use clear exterior, interior, tire, dashboard, and document photos before every pickup."),
        (EducationAudience.owner, "owner-avoid-disputes", "How to avoid disputes", "Operations", "Document fuel, mileage, keys, cleanliness, and policies with timestamped inspection photos."),
        (EducationAudience.renter, "renter-pickup-checks", "What to check before pickup", "Pickup", "Inspect lights, tires, scratches, fuel level, mileage, and key handover before signing."),
        (EducationAudience.renter, "renter-accident-guide", "What to do in an accident", "Safety", "Stay safe, call emergency contacts, upload photos, police report, and insurance report."),
    ]
    for audience, slug, title, section, body in education:
        if not db.query(EducationArticle).filter(EducationArticle.slug == slug).first():
            db.add(EducationArticle(audience=audience, slug=slug, title=title, section=section, body=body, active=True))

    if not db.query(AdminAnnouncement).filter(AdminAnnouncement.title == "Holiday pickup policy update").first():
        db.add(AdminAnnouncement(title="Holiday pickup policy update", body="Owners should confirm key handover and pickup inspections before Eid and summer airport peaks.", target=AnnouncementTarget.owners_only, city="Tangier", active=True, created_by=admin.id, sent_at=datetime.utcnow()))

    if not db.query(CommissionExperiment).filter(CommissionExperiment.name == "Tangier summer commission").first():
        db.add(CommissionExperiment(name="Tangier summer commission", city="Tangier", vehicle_category=None, owner_segment="trusted_owner", commission_bps=1000, active=True, starts_at=datetime.utcnow(), ends_at=datetime.utcnow() + timedelta(days=45), created_by=admin.id))

    if not db.query(VehicleImportJob).filter(VehicleImportJob.owner_id == owner.id).first():
        db.add(VehicleImportJob(owner_id=owner.id, import_type="csv", source_file_url="/uploads/imports/demo-fleet.csv", total_rows=24, processed_rows=23, failed_rows=1, status=ImportJobStatus.partially_completed, result_json={"bulk_photo_upload": True, "bulk_pricing_update": True, "failed_rows": [17]}, completed_at=datetime.utcnow()))

    if not db.query(DatabaseBackup).first():
        db.add(DatabaseBackup(created_by=admin.id, status=BackupStatus.completed, backup_url="/uploads/backups/qabila-seed.sqlite.gz", size_bytes=5242880, health_status="healthy", scheduled=True, completed_at=datetime.utcnow()))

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
            ensure_owner_operations(db, owner, idx)
            owners.append(owner)

        renters = []
        for idx, (email, name, phone) in enumerate(RENTERS):
            renter = get_or_create_user(db, email, name, phone, UserRole.renter, RENTER_PASSWORD, "Verified renter with clean booking history.")
            ensure_trust_wallet_kyc(db, renter, 9 + idx % 12)
            renters.append(renter)

        ensure_catalog(db)
        ensure_rental_operations_catalog(db)
        db.flush()

        today = date.today()
        all_cars = []
        for idx in range(48):
            owner = owners[idx % len(owners)]
            city, hub, lat, lng, _, _ = CITIES[idx % len(CITIES)]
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
                    currency="MAD",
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
            ensure_vehicle_documents_and_maintenance(db, car, idx)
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

        if renters and all_cars:
            renter = renters[0]
            favorite_car = all_cars[0]
            if not db.query(FavoriteCar).filter(FavoriteCar.user_id == renter.id, FavoriteCar.car_id == favorite_car.id).first():
                db.add(FavoriteCar(user_id=renter.id, car_id=favorite_car.id))
            if not db.query(RecentlyViewedCar).filter(RecentlyViewedCar.user_id == renter.id, RecentlyViewedCar.car_id == all_cars[1].id).first():
                db.add(RecentlyViewedCar(user_id=renter.id, car_id=all_cars[1].id))
            if not db.query(Notification).filter(Notification.user_id == renter.id, Notification.title == "Deposit released").first():
                db.add(Notification(user_id=renter.id, channel=NotificationChannel.in_app, title="Deposit released", body="Your demo trip deposit has been released.", metadata_json={"type": "deposit_released"}))
            if not db.query(SecurityEvent).first():
                db.add(SecurityEvent(user_id=renter.id, ip_address="196.12.224.10", event_type="rate_limit_search", severity=SecurityEventSeverity.warning, device_fingerprint="demo-device-ma", metadata_json={"limit": "search", "window": "minute"}))
            demo_booking = db.query(Booking).filter(Booking.car_id == favorite_car.id, Booking.renter_id == renter.id).first()
            if demo_booking:
                demo_booking.base_total_cents = demo_booking.base_total_cents or demo_booking.total_cents
                demo_booking.deposit_cents = demo_booking.deposit_cents or 250000
                if not demo_booking.security_deposit:
                    deposit = SecurityDeposit(
                        booking_id=demo_booking.id,
                        renter_id=renter.id,
                        amount_cents=demo_booking.deposit_cents,
                        currency=favorite_car.currency,
                        status=DepositStatus.partially_charged,
                        charged_cents=45000,
                    )
                    db.add(deposit)
                    db.flush()
                    db.add(DepositTransaction(deposit_id=deposit.id, kind=DepositTransactionKind.authorization, amount_cents=deposit.amount_cents, memo="Seed deposit authorization"))
                    db.add(DepositTransaction(deposit_id=deposit.id, kind=DepositTransactionKind.partial_charge, amount_cents=45000, memo="Seed cleaning fee deduction"))
                if not db.query(TripInspection).filter(TripInspection.booking_id == demo_booking.id).first():
                    db.add(
                        TripInspection(
                            booking_id=demo_booking.id,
                            inspection_type=TripInspectionType.pickup,
                            performed_by=renter.id,
                            status=TripInspectionStatus.approved,
                            photo_urls=["/uploads/demo-pickup-front.jpg", "/uploads/demo-pickup-rear.jpg"],
                            fuel_level_percent=82,
                            mileage=18420,
                            checklist={"exterior": "clean", "tires": "good", "documents": "present"},
                            renter_signature="Youssef Traveler",
                        )
                    )
                    db.add(
                        TripInspection(
                            booking_id=demo_booking.id,
                            inspection_type=TripInspectionType.return_,
                            performed_by=favorite_car.owner_id,
                            status=TripInspectionStatus.problem_reported,
                            photo_urls=["/uploads/demo-return-front.jpg", "/uploads/demo-return-scratch.jpg"],
                            fuel_level_percent=70,
                            mileage=19020,
                            checklist={"exterior": "scratch noted", "interior": "needs cleaning"},
                            owner_signature="Owner representative",
                            comparison_summary={"fuel_difference_percent": -12, "mileage_difference_km": 600, "ai_damage_detection": "review_recommended"},
                            cleaning_fee_cents=45000,
                            total_extra_fee_cents=45000,
                            admin_review_required=True,
                        )
                    )
                if not db.query(DamageClaim).filter(DamageClaim.booking_id == demo_booking.id).first():
                    db.add(
                        DamageClaim(
                            booking_id=demo_booking.id,
                            car_id=favorite_car.id,
                            owner_id=favorite_car.owner_id,
                            renter_id=renter.id,
                            status=DamageClaimStatus.under_review,
                            title="Rear bumper scratch after return",
                            description="Owner uploaded before/after inspection photos and repair estimate.",
                            proof_urls=["/uploads/demo-pickup-rear.jpg", "/uploads/demo-return-scratch.jpg"],
                            estimated_repair_cents=160000,
                        )
                    )
            if not db.query(ModerationQueueItem).first():
                db.add(ModerationQueueItem(queue_type="damage_claims", entity_type="damage_claim", priority="high", summary="Demo damage claim waiting for admin review", metadata_json={"city": "Casablanca"}))

        ensure_growth_operations(db, admin, owners, renters, all_cars)
        ensure_deep_platform_operations(db, admin, owners, renters, all_cars)
        ensure_safety_ai_operations(db, admin, owners, renters, all_cars)

        db.commit()
        print(
            "Seed complete. Demo users: owner@neurodrive.local / renter@neurodrive.local / admin@neurodrive.local. "
            f"Marketplace now has {len(owners)} owners, {len(renters)} renters, {len(all_cars)} seeded cars, and {len(CITIES)} cities."
        )
    finally:
        db.close()


if __name__ == "__main__":
    seed()
