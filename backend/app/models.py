import enum
from datetime import date, datetime

from sqlalchemy import Boolean, Date, DateTime, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy import Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


def enum_values(enum_cls: type[enum.Enum]) -> list[str]:
    return [member.value for member in enum_cls]


class UserRole(str, enum.Enum):
    owner = "owner"
    renter = "renter"
    admin = "admin"
    super_admin = "super_admin"


class CertificationStatus(str, enum.Enum):
    pending = "pending"
    verified = "verified"
    rejected = "rejected"


class BookingStatus(str, enum.Enum):
    pending = "pending"
    confirmed = "confirmed"
    owner_ready = "owner_ready"
    pickup_started = "pickup_started"
    active = "active"
    return_started = "return_started"
    pending_admin_review = "pending_admin_review"
    late_return = "late_return"
    no_show = "no_show"
    cancelled = "cancelled"
    completed = "completed"


class PaymentStatus(str, enum.Enum):
    pending = "pending"
    requires_action = "requires_action"
    paid = "paid"
    failed = "failed"
    refunded = "refunded"


class TripInspectionType(str, enum.Enum):
    pickup = "pickup"
    return_ = "return"


class TripInspectionStatus(str, enum.Enum):
    pending = "pending"
    submitted = "submitted"
    approved = "approved"
    problem_reported = "problem_reported"


class DamageClaimStatus(str, enum.Enum):
    pending = "pending"
    under_review = "under_review"
    accepted = "accepted"
    rejected = "rejected"
    paid = "paid"


class DepositStatus(str, enum.Enum):
    authorization_pending = "authorization_pending"
    hold_active = "hold_active"
    release_scheduled = "release_scheduled"
    released = "released"
    partially_charged = "partially_charged"
    fully_charged = "fully_charged"
    disputed = "disputed"


class DepositTransactionKind(str, enum.Enum):
    authorization = "authorization"
    hold = "hold"
    release = "release"
    partial_charge = "partial_charge"
    full_charge = "full_charge"
    refund = "refund"


class InsuranceCoverageType(str, enum.Enum):
    basic = "basic"
    premium = "premium"
    full_protection = "full_protection"


class RentalContractStatus(str, enum.Enum):
    draft = "draft"
    generated = "generated"
    signed = "signed"
    void = "void"


class MaintenanceStatus(str, enum.Enum):
    scheduled = "scheduled"
    in_progress = "in_progress"
    completed = "completed"
    overdue = "overdue"


class CancellationPolicyType(str, enum.Enum):
    flexible = "flexible"
    moderate = "moderate"
    strict = "strict"
    non_refundable = "non_refundable"


class OwnerVerificationLevel(str, enum.Enum):
    new_owner = "new_owner"
    verified_owner = "verified_owner"
    trusted_owner = "trusted_owner"
    premium_owner = "premium_owner"
    fleet_partner = "fleet_partner"


class ModerationQueueStatus(str, enum.Enum):
    open = "open"
    assigned = "assigned"
    resolved = "resolved"
    dismissed = "dismissed"


class SecurityEventSeverity(str, enum.Enum):
    info = "info"
    warning = "warning"
    high = "high"
    critical = "critical"


class ImpersonationStatus(str, enum.Enum):
    active = "active"
    ended = "ended"
    revoked = "revoked"


class BlacklistSubjectType(str, enum.Enum):
    license_plate = "license_plate"
    vin = "vin"
    phone = "phone"
    email = "email"
    payment_card = "payment_card"


class NoShowStatus(str, enum.Enum):
    pending_review = "pending_review"
    charged = "charged"
    waived = "waived"
    resolved = "resolved"


class FuelPolicyType(str, enum.Enum):
    full_to_full = "full_to_full"
    same_to_same = "same_to_same"
    prepaid_fuel = "prepaid_fuel"
    electric_charge = "electric_charge"


class ExtraServiceType(str, enum.Enum):
    child_seat = "child_seat"
    gps_device = "gps_device"
    wifi_hotspot = "wifi_hotspot"
    extra_driver = "extra_driver"
    airport_delivery = "airport_delivery"
    hotel_delivery = "hotel_delivery"
    premium_cleaning = "premium_cleaning"
    full_fuel_package = "full_fuel_package"


class ExtraDriverStatus(str, enum.Enum):
    pending = "pending"
    kyc_required = "kyc_required"
    owner_review = "owner_review"
    approved = "approved"
    rejected = "rejected"


class BusinessRentalStatus(str, enum.Enum):
    pending_admin_approval = "pending_admin_approval"
    approved = "approved"
    rejected = "rejected"
    suspended = "suspended"


class LongTermRentalStatus(str, enum.Enum):
    requested = "requested"
    active = "active"
    renewal_requested = "renewal_requested"
    completed = "completed"
    cancelled = "cancelled"


class DemandSignalType(str, enum.Enum):
    summer_holiday = "summer_holiday"
    eid = "eid"
    weekend = "weekend"
    airport_peak = "airport_peak"
    city_event = "city_event"


class RenterTrustLevel(str, enum.Enum):
    new_renter = "new_renter"
    verified_renter = "verified_renter"
    trusted_renter = "trusted_renter"
    premium_renter = "premium_renter"


class ExportReportFormat(str, enum.Enum):
    csv = "csv"
    pdf = "pdf"


class ExportReportStatus(str, enum.Enum):
    queued = "queued"
    processing = "processing"
    ready = "ready"
    failed = "failed"


class WebhookDeliveryStatus(str, enum.Enum):
    pending = "pending"
    delivered = "delivered"
    failed = "failed"


class MobilePlatform(str, enum.Enum):
    ios = "ios"
    android = "android"
    web = "web"


class ReasonCodeCategory(str, enum.Enum):
    user = "user"
    vehicle = "vehicle"
    refund = "refund"
    review = "review"
    deposit = "deposit"
    damage = "damage"
    impersonation = "impersonation"


class HandoverQrStatus(str, enum.Enum):
    generated = "generated"
    scanned = "scanned"
    expired = "expired"
    cancelled = "cancelled"


class ContractVersionStatus(str, enum.Enum):
    draft = "draft"
    active = "active"
    superseded = "superseded"
    signed = "signed"


class IdentityCheckStatus(str, enum.Enum):
    clear = "clear"
    duplicate_warning = "duplicate_warning"
    suspicious = "suspicious"
    blocked = "blocked"


class CancellationActorType(str, enum.Enum):
    owner = "owner"
    renter = "renter"
    admin = "admin"


class TripExtensionStatus(str, enum.Enum):
    requested = "requested"
    accepted = "accepted"
    rejected = "rejected"
    paid = "paid"
    cancelled = "cancelled"


class EmergencyType(str, enum.Enum):
    accident = "accident"
    breakdown = "breakdown"
    police_issue = "police_issue"
    lost_key = "lost_key"
    tire_problem = "tire_problem"
    fuel_problem = "fuel_problem"
    medical_emergency = "medical_emergency"


class EmergencyStatus(str, enum.Enum):
    open = "open"
    owner_notified = "owner_notified"
    admin_notified = "admin_notified"
    resolved = "resolved"
    closed = "closed"


class LostItemStatus(str, enum.Enum):
    reported = "reported"
    found = "found"
    matched = "matched"
    returned = "returned"
    closed = "closed"


class ReplacementOfferStatus(str, enum.Enum):
    proposed = "proposed"
    accepted = "accepted"
    rejected = "rejected"
    forced_by_admin = "forced_by_admin"
    refunded = "refunded"


class CalendarSyncProvider(str, enum.Enum):
    ical = "ical"
    google = "google"
    manual = "manual"


class FeatureFlagStatus(str, enum.Enum):
    enabled = "enabled"
    disabled = "disabled"


class PrivacyRequestStatus(str, enum.Enum):
    requested = "requested"
    processing = "processing"
    completed = "completed"
    rejected = "rejected"


class OwnerPayoutStatus(str, enum.Enum):
    pending = "pending"
    held = "held"
    approved = "approved"
    paid = "paid"
    failed = "failed"
    partially_paid = "partially_paid"


class DamagePhotoComparisonStatus(str, enum.Enum):
    pending_ai_review = "pending_ai_review"
    owner_confirmed = "owner_confirmed"
    renter_disputed = "renter_disputed"
    admin_review = "admin_review"
    resolved = "resolved"


class DocumentOcrStatus(str, enum.Enum):
    extracted = "extracted"
    blurry = "blurry"
    suspicious = "suspicious"
    sent_to_admin_review = "sent_to_admin_review"
    approved = "approved"
    rejected = "rejected"


class KeyHandoverStatus(str, enum.Enum):
    pending = "pending"
    owner_handed_over = "owner_handed_over"
    renter_received = "renter_received"
    key_returned = "key_returned"
    lost_key_reported = "lost_key_reported"
    disputed = "disputed"
    resolved = "resolved"


class PolicyViolationType(str, enum.Enum):
    smoking = "smoking"
    pet = "pet"
    cleaning = "cleaning"
    unsafe_vehicle = "unsafe_vehicle"
    other = "other"


class PolicyViolationStatus(str, enum.Enum):
    reported = "reported"
    owner_evidence_uploaded = "owner_evidence_uploaded"
    renter_disputed = "renter_disputed"
    admin_review = "admin_review"
    approved = "approved"
    rejected = "rejected"
    charged = "charged"


class TrafficFineType(str, enum.Enum):
    speeding_ticket = "speeding_ticket"
    parking_ticket = "parking_ticket"
    toll_violation = "toll_violation"
    red_light_violation = "red_light_violation"
    other = "other"


class ChargeReviewStatus(str, enum.Enum):
    reported = "reported"
    pending_admin_review = "pending_admin_review"
    disputed = "disputed"
    approved = "approved"
    rejected = "rejected"
    paid = "paid"


class AccidentReportStatus(str, enum.Enum):
    reported = "reported"
    owner_notified = "owner_notified"
    admin_notified = "admin_notified"
    insurance_claim_created = "insurance_claim_created"
    resolved = "resolved"
    closed = "closed"


class VehicleImmobilizationStatus(str, enum.Enum):
    active = "active"
    under_maintenance = "under_maintenance"
    accident_reported = "accident_reported"
    insurance_claim_open = "insurance_claim_open"
    documents_expired = "documents_expired"
    admin_suspended = "admin_suspended"
    owner_paused = "owner_paused"
    awaiting_inspection = "awaiting_inspection"


class FraudRuleAction(str, enum.Enum):
    block_booking = "block_booking"
    require_manual_review = "require_manual_review"
    flag_user = "flag_user"
    flag_owner = "flag_owner"
    increase_deposit = "increase_deposit"


class UserReportType(str, enum.Enum):
    fake_owner = "fake_owner"
    fake_car = "fake_car"
    bad_behavior = "bad_behavior"
    harassment_in_chat = "harassment_in_chat"
    unsafe_vehicle = "unsafe_vehicle"
    payment_problem = "payment_problem"
    review_abuse = "review_abuse"


class UserReportStatus(str, enum.Enum):
    submitted = "submitted"
    investigating = "investigating"
    action_taken = "action_taken"
    dismissed = "dismissed"
    closed = "closed"


class BookingRiskLabel(str, enum.Enum):
    low_risk = "low_risk"
    medium_risk = "medium_risk"
    high_risk = "high_risk"
    requires_manual_review = "requires_manual_review"


class EducationAudience(str, enum.Enum):
    owner = "owner"
    renter = "renter"


class AnnouncementTarget(str, enum.Enum):
    all_users = "all_users"
    owners_only = "owners_only"
    renters_only = "renters_only"
    city = "city"


class ImportJobStatus(str, enum.Enum):
    queued = "queued"
    processing = "processing"
    completed = "completed"
    failed = "failed"
    partially_completed = "partially_completed"


class BackupStatus(str, enum.Enum):
    queued = "queued"
    running = "running"
    completed = "completed"
    failed = "failed"
    restored = "restored"


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[str] = mapped_column(String(140), nullable=False)
    phone: Mapped[str | None] = mapped_column(String(40))
    role: Mapped[UserRole] = mapped_column(
        SAEnum(UserRole, values_callable=enum_values, native_enum=False),
        default=UserRole.renter,
        nullable=False,
    )
    avatar_url: Mapped[str | None] = mapped_column(String(500))
    bio: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    certification: Mapped["LegalCertification | None"] = relationship(
        back_populates="owner",
        cascade="all, delete-orphan",
        uselist=False,
    )
    cars: Mapped[list["Car"]] = relationship(back_populates="owner", cascade="all, delete-orphan")
    bookings: Mapped[list["Booking"]] = relationship(back_populates="renter")
    reviews: Mapped[list["Review"]] = relationship(back_populates="reviewer")


class LegalCertification(Base):
    __tablename__ = "legal_certifications"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"), unique=True, nullable=False)
    document_name: Mapped[str] = mapped_column(String(180), nullable=False)
    issuing_authority: Mapped[str] = mapped_column(String(180), nullable=False)
    certificate_number: Mapped[str] = mapped_column(String(120), nullable=False)
    file_url: Mapped[str | None] = mapped_column(String(500))
    status: Mapped[CertificationStatus] = mapped_column(
        SAEnum(CertificationStatus, values_callable=enum_values, native_enum=False),
        default=CertificationStatus.pending,
        nullable=False,
    )
    submitted_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    verified_at: Mapped[datetime | None] = mapped_column(DateTime)
    rejection_reason: Mapped[str | None] = mapped_column(Text)

    owner: Mapped[User] = relationship(back_populates="certification")


class Car(Base):
    __tablename__ = "cars"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    make: Mapped[str] = mapped_column(String(80), nullable=False)
    model: Mapped[str] = mapped_column(String(80), nullable=False)
    year: Mapped[int] = mapped_column(Integer, nullable=False)
    category: Mapped[str] = mapped_column(String(60), default="sedan", nullable=False)
    location_city: Mapped[str] = mapped_column(String(120), index=True, nullable=False)
    location_country: Mapped[str] = mapped_column(String(120), default="Morocco", nullable=False)
    pickup_address: Mapped[str] = mapped_column(String(255), nullable=False)
    latitude: Mapped[float | None]
    longitude: Mapped[float | None]
    daily_rate_cents: Mapped[int] = mapped_column(Integer, nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="MAD", nullable=False)
    seats: Mapped[int] = mapped_column(Integer, default=5, nullable=False)
    transmission: Mapped[str] = mapped_column(String(40), default="automatic", nullable=False)
    electric: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    autonomy_score: Mapped[int] = mapped_column(Integer, default=82, nullable=False)
    image_url: Mapped[str | None] = mapped_column(String(500))
    description: Mapped[str | None] = mapped_column(Text)
    availability_start: Mapped[date] = mapped_column(Date, nullable=False)
    availability_end: Mapped[date] = mapped_column(Date, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    owner: Mapped[User] = relationship(back_populates="cars")
    bookings: Mapped[list["Booking"]] = relationship(back_populates="car")
    reviews: Mapped[list["Review"]] = relationship(back_populates="car", cascade="all, delete-orphan")


class Booking(Base):
    __tablename__ = "bookings"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    car_id: Mapped[int] = mapped_column(ForeignKey("cars.id"), index=True, nullable=False)
    renter_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    total_cents: Mapped[int] = mapped_column(Integer, nullable=False)
    base_total_cents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    insurance_total_cents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    delivery_fee_cents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    extra_fee_cents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    deposit_cents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    insurance_product_id: Mapped[int | None] = mapped_column(ForeignKey("insurance_products.id"))
    cancellation_policy_type: Mapped[CancellationPolicyType] = mapped_column(
        SAEnum(CancellationPolicyType, values_callable=enum_values, native_enum=False),
        default=CancellationPolicyType.moderate,
        nullable=False,
    )
    pickup_location_type: Mapped[str] = mapped_column(String(80), default="owner_location", nullable=False)
    delivery_address: Mapped[str | None] = mapped_column(String(255))
    delivery_distance_km: Mapped[float | None] = mapped_column(Float)
    scheduled_return_at: Mapped[datetime | None] = mapped_column(DateTime)
    no_show_fee_cents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    late_return_fee_cents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    mileage_limit_km_per_day: Mapped[int] = mapped_column(Integer, default=300, nullable=False)
    extra_mileage_rate_cents: Mapped[int] = mapped_column(Integer, default=200, nullable=False)
    unlimited_mileage: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    fuel_policy: Mapped[FuelPolicyType] = mapped_column(
        SAEnum(FuelPolicyType, values_callable=enum_values, native_enum=False),
        default=FuelPolicyType.same_to_same,
        nullable=False,
    )
    long_term_mode: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    weekly_discount_bps: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    monthly_discount_bps: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    business_account_id: Mapped[int | None] = mapped_column(ForeignKey("business_rental_accounts.id"))
    blocked_until_resolved: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    renter_risk_score: Mapped[int] = mapped_column(Integer, default=20, nullable=False)
    manual_review_required: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    status: Mapped[BookingStatus] = mapped_column(
        SAEnum(BookingStatus, values_callable=enum_values, native_enum=False),
        default=BookingStatus.pending,
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    car: Mapped[Car] = relationship(back_populates="bookings")
    renter: Mapped[User] = relationship(back_populates="bookings")
    payment: Mapped["Payment | None"] = relationship(
        back_populates="booking",
        cascade="all, delete-orphan",
        uselist=False,
    )
    review: Mapped["Review | None"] = relationship(back_populates="booking", uselist=False)
    inspections: Mapped[list["TripInspection"]] = relationship(back_populates="booking", cascade="all, delete-orphan")
    security_deposit: Mapped["SecurityDeposit | None"] = relationship(back_populates="booking", cascade="all, delete-orphan", uselist=False)
    insurance_selection: Mapped["BookingInsurance | None"] = relationship(back_populates="booking", cascade="all, delete-orphan", uselist=False)
    rental_contract: Mapped["RentalContract | None"] = relationship(back_populates="booking", cascade="all, delete-orphan", uselist=False)
    damage_claims: Mapped[list["DamageClaim"]] = relationship(back_populates="booking", cascade="all, delete-orphan")
    timeline_events: Mapped[list["BookingTimelineEvent"]] = relationship(back_populates="booking", cascade="all, delete-orphan")
    booking_extras: Mapped[list["BookingExtra"]] = relationship(back_populates="booking", cascade="all, delete-orphan")
    extra_drivers: Mapped[list["ExtraDriver"]] = relationship(back_populates="booking", cascade="all, delete-orphan")


class Payment(Base):
    __tablename__ = "payments"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    booking_id: Mapped[int] = mapped_column(ForeignKey("bookings.id"), unique=True, nullable=False)
    renter_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    amount_cents: Mapped[int] = mapped_column(Integer, nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False)
    provider: Mapped[str] = mapped_column(String(40), default="stripe", nullable=False)
    provider_payment_id: Mapped[str | None] = mapped_column(String(255), index=True)
    provider_client_secret: Mapped[str | None] = mapped_column(String(255))
    checkout_url: Mapped[str | None] = mapped_column(String(500))
    status: Mapped[PaymentStatus] = mapped_column(
        SAEnum(PaymentStatus, values_callable=enum_values, native_enum=False),
        default=PaymentStatus.pending,
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    paid_at: Mapped[datetime | None] = mapped_column(DateTime)

    booking: Mapped[Booking] = relationship(back_populates="payment")


class Review(Base):
    __tablename__ = "reviews"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    booking_id: Mapped[int] = mapped_column(ForeignKey("bookings.id"), unique=True, nullable=False)
    car_id: Mapped[int] = mapped_column(ForeignKey("cars.id"), index=True, nullable=False)
    reviewer_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    rating: Mapped[int] = mapped_column(Integer, nullable=False)
    comment: Mapped[str] = mapped_column(Text, nullable=False)
    vehicle_ratings_json: Mapped[dict | None] = mapped_column(JSON)
    owner_ratings_json: Mapped[dict | None] = mapped_column(JSON)
    renter_ratings_json: Mapped[dict | None] = mapped_column(JSON)
    moderation_status: Mapped[str] = mapped_column(String(40), default="visible", nullable=False)
    suspicious_score: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    reported_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    booking: Mapped[Booking] = relationship(back_populates="review")
    car: Mapped[Car] = relationship(back_populates="reviews")
    reviewer: Mapped[User] = relationship(back_populates="reviews")


class UserAccountState(str, enum.Enum):
    active = "active"
    pending_verification = "pending_verification"
    suspended = "suspended"
    banned = "banned"


class KycStatus(str, enum.Enum):
    not_started = "not_started"
    pending = "pending"
    approved = "approved"
    rejected = "rejected"


class DocumentKind(str, enum.Enum):
    identity = "identity"
    cin = "cin"
    driver_license = "driver_license"
    passport = "passport"
    national_id = "national_id"
    owner_identity = "owner_identity"
    address = "address"
    business_license = "business_license"
    business_registration = "business_registration"
    tax = "tax"
    car_registration = "car_registration"
    vehicle_registration = "vehicle_registration"
    insurance = "insurance"
    inspection = "inspection"
    technical_inspection = "technical_inspection"
    damage = "damage"
    bank = "bank"


class DocumentStatus(str, enum.Enum):
    valid = "valid"
    submitted = "submitted"
    pending_review = "pending_review"
    approved = "approved"
    rejected = "rejected"
    expired = "expired"


class VehicleStatus(str, enum.Enum):
    draft = "draft"
    pending_approval = "pending_approval"
    approved = "approved"
    rejected = "rejected"
    suspended = "suspended"
    active = "active"
    in_rental = "in_rental"
    maintenance = "maintenance"
    archived = "archived"


class TicketStatus(str, enum.Enum):
    open = "open"
    pending = "pending"
    escalated = "escalated"
    resolved = "resolved"
    closed = "closed"


class DisputeStatus(str, enum.Enum):
    open = "open"
    under_review = "under_review"
    accepted = "accepted"
    rejected = "rejected"
    refunded = "refunded"
    closed = "closed"


class NotificationChannel(str, enum.Enum):
    in_app = "in_app"
    email = "email"
    sms = "sms"
    push = "push"


class FraudSeverity(str, enum.Enum):
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"


class WalletTransactionKind(str, enum.Enum):
    credit = "credit"
    debit = "debit"
    hold = "hold"
    release = "release"
    refund = "refund"
    payout = "payout"
    loyalty = "loyalty"


class UserTrustProfile(Base):
    __tablename__ = "user_trust_profiles"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), unique=True, index=True, nullable=False)
    account_state: Mapped[UserAccountState] = mapped_column(
        SAEnum(UserAccountState, values_callable=enum_values, native_enum=False),
        default=UserAccountState.pending_verification,
        nullable=False,
    )
    email_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    phone_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    device_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    two_factor_enabled: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    risk_score: Mapped[int] = mapped_column(Integer, default=15, nullable=False)
    risk_level: Mapped[str] = mapped_column(String(40), default="low", nullable=False)
    last_login_ip: Mapped[str | None] = mapped_column(String(80))
    last_login_country: Mapped[str | None] = mapped_column(String(80))
    failed_login_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


class KycCase(Base):
    __tablename__ = "kyc_cases"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    status: Mapped[KycStatus] = mapped_column(
        SAEnum(KycStatus, values_callable=enum_values, native_enum=False),
        default=KycStatus.pending,
        nullable=False,
    )
    provider: Mapped[str] = mapped_column(String(80), default="manual_review", nullable=False)
    score: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text)
    rejection_reason: Mapped[str | None] = mapped_column(Text)
    submitted_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    decided_at: Mapped[datetime | None] = mapped_column(DateTime)
    decided_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"))


class VerificationDocument(Base):
    __tablename__ = "verification_documents"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), index=True)
    car_id: Mapped[int | None] = mapped_column(ForeignKey("cars.id"), index=True)
    kind: Mapped[DocumentKind] = mapped_column(
        SAEnum(DocumentKind, values_callable=enum_values, native_enum=False),
        nullable=False,
    )
    status: Mapped[DocumentStatus] = mapped_column(
        SAEnum(DocumentStatus, values_callable=enum_values, native_enum=False),
        default=DocumentStatus.pending_review,
        nullable=False,
    )
    file_url: Mapped[str | None] = mapped_column(String(500))
    external_reference: Mapped[str | None] = mapped_column(String(180))
    metadata_json: Mapped[dict | None] = mapped_column(JSON)
    rejection_reason: Mapped[str | None] = mapped_column(Text)
    expires_at: Mapped[date | None] = mapped_column(Date)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime)
    reviewed_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"))


class VehicleOperationalProfile(Base):
    __tablename__ = "vehicle_operational_profiles"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    car_id: Mapped[int] = mapped_column(ForeignKey("cars.id"), unique=True, index=True, nullable=False)
    trim: Mapped[str | None] = mapped_column(String(120))
    vin: Mapped[str | None] = mapped_column(String(64), index=True)
    registration_number: Mapped[str | None] = mapped_column(String(120), index=True)
    license_plate: Mapped[str | None] = mapped_column(String(80), index=True)
    fuel_type: Mapped[str | None] = mapped_column(String(60))
    engine_size: Mapped[str | None] = mapped_column(String(60))
    horsepower: Mapped[int | None] = mapped_column(Integer)
    mileage: Mapped[int | None] = mapped_column(Integer)
    doors: Mapped[int | None] = mapped_column(Integer)
    color: Mapped[str | None] = mapped_column(String(80))
    features: Mapped[list | None] = mapped_column(JSON)
    safety_features: Mapped[list | None] = mapped_column(JSON)
    gps_available: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    insurance_details: Mapped[dict | None] = mapped_column(JSON)
    maintenance_history: Mapped[list | None] = mapped_column(JSON)
    inspection_records: Mapped[list | None] = mapped_column(JSON)
    rental_rules: Mapped[str | None] = mapped_column(Text)
    pickup_instructions: Mapped[str | None] = mapped_column(Text)
    cancellation_policy: Mapped[str | None] = mapped_column(Text)
    delivery_options: Mapped[dict | None] = mapped_column(JSON)
    media: Mapped[dict | None] = mapped_column(JSON)
    tour_url: Mapped[str | None] = mapped_column(String(500))
    instant_booking: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    dynamic_pricing_enabled: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    min_notice_hours: Mapped[int] = mapped_column(Integer, default=12, nullable=False)
    buffer_hours: Mapped[int] = mapped_column(Integer, default=2, nullable=False)
    status: Mapped[VehicleStatus] = mapped_column(
        SAEnum(VehicleStatus, values_callable=enum_values, native_enum=False),
        default=VehicleStatus.draft,
        nullable=False,
    )
    approved_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    approved_at: Mapped[datetime | None] = mapped_column(DateTime)
    rejection_reason: Mapped[str | None] = mapped_column(Text)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


class AvailabilityBlock(Base):
    __tablename__ = "availability_blocks"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    car_id: Mapped[int] = mapped_column(ForeignKey("cars.id"), index=True, nullable=False)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    reason: Mapped[str] = mapped_column(String(160), default="owner_block", nullable=False)
    created_by: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class DynamicPricingRule(Base):
    __tablename__ = "dynamic_pricing_rules"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    owner_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), index=True)
    car_id: Mapped[int | None] = mapped_column(ForeignKey("cars.id"), index=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    rule_type: Mapped[str] = mapped_column(String(80), default="demand_multiplier", nullable=False)
    multiplier: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)
    start_date: Mapped[date | None] = mapped_column(Date)
    end_date: Mapped[date | None] = mapped_column(Date)
    conditions: Mapped[dict | None] = mapped_column(JSON)
    active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class Coupon(Base):
    __tablename__ = "coupons"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    code: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    discount_type: Mapped[str] = mapped_column(String(40), default="percent", nullable=False)
    discount_value: Mapped[int] = mapped_column(Integer, nullable=False)
    starts_at: Mapped[datetime | None] = mapped_column(DateTime)
    ends_at: Mapped[datetime | None] = mapped_column(DateTime)
    max_redemptions: Mapped[int | None] = mapped_column(Integer)
    redemption_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class Wallet(Base):
    __tablename__ = "wallets"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), unique=True, index=True, nullable=False)
    balance_cents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    reward_points: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="MAD", nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


class WalletTransaction(Base):
    __tablename__ = "wallet_transactions"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    wallet_id: Mapped[int] = mapped_column(ForeignKey("wallets.id"), index=True, nullable=False)
    kind: Mapped[WalletTransactionKind] = mapped_column(
        SAEnum(WalletTransactionKind, values_callable=enum_values, native_enum=False),
        nullable=False,
    )
    amount_cents: Mapped[int] = mapped_column(Integer, nullable=False)
    points: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    reference_type: Mapped[str | None] = mapped_column(String(80))
    reference_id: Mapped[int | None] = mapped_column(Integer)
    memo: Mapped[str | None] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class SupportTicket(Base):
    __tablename__ = "support_tickets"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    assigned_to: Mapped[int | None] = mapped_column(ForeignKey("users.id"), index=True)
    subject: Mapped[str] = mapped_column(String(180), nullable=False)
    category: Mapped[str] = mapped_column(String(80), default="general", nullable=False)
    priority: Mapped[str] = mapped_column(String(40), default="normal", nullable=False)
    status: Mapped[TicketStatus] = mapped_column(
        SAEnum(TicketStatus, values_callable=enum_values, native_enum=False),
        default=TicketStatus.open,
        nullable=False,
    )
    description: Mapped[str] = mapped_column(Text, nullable=False)
    resolution: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


class Dispute(Base):
    __tablename__ = "disputes"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    booking_id: Mapped[int] = mapped_column(ForeignKey("bookings.id"), index=True, nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    status: Mapped[DisputeStatus] = mapped_column(
        SAEnum(DisputeStatus, values_callable=enum_values, native_enum=False),
        default=DisputeStatus.open,
        nullable=False,
    )
    reason: Mapped[str] = mapped_column(String(180), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    requested_amount_cents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    resolution: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime)


class Notification(Base):
    __tablename__ = "notifications"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    channel: Mapped[NotificationChannel] = mapped_column(
        SAEnum(NotificationChannel, values_callable=enum_values, native_enum=False),
        default=NotificationChannel.in_app,
        nullable=False,
    )
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    metadata_json: Mapped[dict | None] = mapped_column(JSON)
    read_at: Mapped[datetime | None] = mapped_column(DateTime)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class Conversation(Base):
    __tablename__ = "conversations"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    booking_id: Mapped[int | None] = mapped_column(ForeignKey("bookings.id"), index=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    renter_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    subject: Mapped[str] = mapped_column(String(180), default="Rental conversation", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    conversation_id: Mapped[int] = mapped_column(ForeignKey("conversations.id"), index=True, nullable=False)
    sender_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    attachment_url: Mapped[str | None] = mapped_column(String(500))
    read_at: Mapped[datetime | None] = mapped_column(DateTime)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class FraudSignal(Base):
    __tablename__ = "fraud_signals"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), index=True)
    booking_id: Mapped[int | None] = mapped_column(ForeignKey("bookings.id"), index=True)
    signal_type: Mapped[str] = mapped_column(String(100), nullable=False)
    severity: Mapped[FraudSeverity] = mapped_column(
        SAEnum(FraudSeverity, values_callable=enum_values, native_enum=False),
        default=FraudSeverity.low,
        nullable=False,
    )
    score: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    resolved: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    actor_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), index=True)
    action: Mapped[str] = mapped_column(String(120), index=True, nullable=False)
    entity_type: Mapped[str] = mapped_column(String(80), nullable=False)
    entity_id: Mapped[str | None] = mapped_column(String(80))
    ip_address: Mapped[str | None] = mapped_column(String(80))
    metadata_json: Mapped[dict | None] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class CommissionRule(Base):
    __tablename__ = "commission_rules"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    percentage_bps: Mapped[int] = mapped_column(Integer, default=1200, nullable=False)
    fixed_fee_cents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    country: Mapped[str | None] = mapped_column(String(120))
    category: Mapped[str | None] = mapped_column(String(80))
    active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class InsuranceProduct(Base):
    __tablename__ = "insurance_products"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    coverage_type: Mapped[InsuranceCoverageType] = mapped_column(
        SAEnum(InsuranceCoverageType, values_callable=enum_values, native_enum=False),
        default=InsuranceCoverageType.basic,
        nullable=False,
    )
    daily_rate_cents: Mapped[int] = mapped_column(Integer, nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="MAD", nullable=False)
    deductible_cents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    coverage_limit_cents: Mapped[int | None] = mapped_column(Integer)
    terms_text: Mapped[str | None] = mapped_column(Text)
    terms_url: Mapped[str | None] = mapped_column(String(500))
    active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class BookingInsurance(Base):
    __tablename__ = "booking_insurance"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    booking_id: Mapped[int] = mapped_column(ForeignKey("bookings.id"), unique=True, nullable=False)
    product_id: Mapped[int | None] = mapped_column(ForeignKey("insurance_products.id"))
    coverage_type: Mapped[InsuranceCoverageType] = mapped_column(
        SAEnum(InsuranceCoverageType, values_callable=enum_values, native_enum=False),
        nullable=False,
    )
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    daily_rate_cents: Mapped[int] = mapped_column(Integer, nullable=False)
    days: Mapped[int] = mapped_column(Integer, nullable=False)
    total_cents: Mapped[int] = mapped_column(Integer, nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="MAD", nullable=False)
    terms_snapshot: Mapped[str | None] = mapped_column(Text)
    document_url: Mapped[str | None] = mapped_column(String(500))
    selected_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    booking: Mapped[Booking] = relationship(back_populates="insurance_selection")


class SecurityDeposit(Base):
    __tablename__ = "security_deposits"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    booking_id: Mapped[int] = mapped_column(ForeignKey("bookings.id"), unique=True, nullable=False)
    renter_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    amount_cents: Mapped[int] = mapped_column(Integer, nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="MAD", nullable=False)
    status: Mapped[DepositStatus] = mapped_column(
        SAEnum(DepositStatus, values_callable=enum_values, native_enum=False),
        default=DepositStatus.authorization_pending,
        nullable=False,
    )
    charged_cents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    released_cents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    release_delay_hours: Mapped[int] = mapped_column(Integer, default=48, nullable=False)
    authorized_at: Mapped[datetime | None] = mapped_column(DateTime)
    held_at: Mapped[datetime | None] = mapped_column(DateTime)
    release_scheduled_at: Mapped[datetime | None] = mapped_column(DateTime)
    released_at: Mapped[datetime | None] = mapped_column(DateTime)
    admin_approved_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    admin_approved_at: Mapped[datetime | None] = mapped_column(DateTime)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    booking: Mapped[Booking] = relationship(back_populates="security_deposit")
    transactions: Mapped[list["DepositTransaction"]] = relationship(back_populates="deposit", cascade="all, delete-orphan")


class DepositTransaction(Base):
    __tablename__ = "deposit_transactions"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    deposit_id: Mapped[int] = mapped_column(ForeignKey("security_deposits.id"), index=True, nullable=False)
    kind: Mapped[DepositTransactionKind] = mapped_column(
        SAEnum(DepositTransactionKind, values_callable=enum_values, native_enum=False),
        nullable=False,
    )
    amount_cents: Mapped[int] = mapped_column(Integer, nullable=False)
    memo: Mapped[str | None] = mapped_column(String(255))
    created_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    deposit: Mapped[SecurityDeposit] = relationship(back_populates="transactions")


class TripInspection(Base):
    __tablename__ = "trip_inspections"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    booking_id: Mapped[int] = mapped_column(ForeignKey("bookings.id"), index=True, nullable=False)
    inspection_type: Mapped[TripInspectionType] = mapped_column(
        SAEnum(TripInspectionType, values_callable=enum_values, native_enum=False),
        nullable=False,
    )
    performed_by: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    status: Mapped[TripInspectionStatus] = mapped_column(
        SAEnum(TripInspectionStatus, values_callable=enum_values, native_enum=False),
        default=TripInspectionStatus.submitted,
        nullable=False,
    )
    photo_urls: Mapped[list | None] = mapped_column(JSON)
    fuel_level_percent: Mapped[int] = mapped_column(Integer, nullable=False)
    mileage: Mapped[int] = mapped_column(Integer, nullable=False)
    checklist: Mapped[dict | None] = mapped_column(JSON)
    cleanliness_checklist: Mapped[dict | None] = mapped_column(JSON)
    fuel_gauge_photo_urls: Mapped[list | None] = mapped_column(JSON)
    cleanliness_score: Mapped[int | None] = mapped_column(Integer)
    condition_notes: Mapped[str | None] = mapped_column(Text)
    renter_signature: Mapped[str | None] = mapped_column(String(255))
    owner_signature: Mapped[str | None] = mapped_column(String(255))
    comparison_summary: Mapped[dict | None] = mapped_column(JSON)
    late_fee_cents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    damage_fee_cents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    cleaning_fee_cents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    fuel_fee_cents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    mileage_fee_cents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    total_extra_fee_cents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    admin_review_required: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime)

    booking: Mapped[Booking] = relationship(back_populates="inspections")


class DamageClaim(Base):
    __tablename__ = "damage_claims"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    booking_id: Mapped[int] = mapped_column(ForeignKey("bookings.id"), index=True, nullable=False)
    car_id: Mapped[int] = mapped_column(ForeignKey("cars.id"), index=True, nullable=False)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    renter_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    status: Mapped[DamageClaimStatus] = mapped_column(
        SAEnum(DamageClaimStatus, values_callable=enum_values, native_enum=False),
        default=DamageClaimStatus.pending,
        nullable=False,
    )
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    proof_urls: Mapped[list | None] = mapped_column(JSON)
    renter_response: Mapped[str | None] = mapped_column(Text)
    estimated_repair_cents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    approved_charge_cents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    deposit_deduction_cents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    admin_notes: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime)

    booking: Mapped[Booking] = relationship(back_populates="damage_claims")


class RentalContract(Base):
    __tablename__ = "rental_contracts"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    booking_id: Mapped[int] = mapped_column(ForeignKey("bookings.id"), unique=True, nullable=False)
    status: Mapped[RentalContractStatus] = mapped_column(
        SAEnum(RentalContractStatus, values_callable=enum_values, native_enum=False),
        default=RentalContractStatus.generated,
        nullable=False,
    )
    pdf_url: Mapped[str] = mapped_column(String(500), nullable=False)
    content_json: Mapped[dict | None] = mapped_column(JSON)
    renter_signature: Mapped[str | None] = mapped_column(String(255))
    owner_signature: Mapped[str | None] = mapped_column(String(255))
    generated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    signed_at: Mapped[datetime | None] = mapped_column(DateTime)

    booking: Mapped[Booking] = relationship(back_populates="rental_contract")


class CancellationPolicy(Base):
    __tablename__ = "cancellation_policies"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    policy_type: Mapped[CancellationPolicyType] = mapped_column(
        SAEnum(CancellationPolicyType, values_callable=enum_values, native_enum=False),
        unique=True,
        nullable=False,
    )
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    free_cancellation_hours: Mapped[int] = mapped_column(Integer, default=48, nullable=False)
    partial_refund_hours: Mapped[int] = mapped_column(Integer, default=24, nullable=False)
    partial_refund_percent: Mapped[int] = mapped_column(Integer, default=50, nullable=False)
    owner_penalty_cents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    renter_penalty_cents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    admin_override_allowed: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class VehicleMaintenanceRecord(Base):
    __tablename__ = "vehicle_maintenance_records"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    car_id: Mapped[int] = mapped_column(ForeignKey("cars.id"), index=True, nullable=False)
    maintenance_type: Mapped[str] = mapped_column(String(100), nullable=False)
    status: Mapped[MaintenanceStatus] = mapped_column(
        SAEnum(MaintenanceStatus, values_callable=enum_values, native_enum=False),
        default=MaintenanceStatus.scheduled,
        nullable=False,
    )
    due_date: Mapped[date | None] = mapped_column(Date)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime)
    mileage_due: Mapped[int | None] = mapped_column(Integer)
    cost_cents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    makes_vehicle_unavailable: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class FavoriteCar(Base):
    __tablename__ = "favorite_cars"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    car_id: Mapped[int] = mapped_column(ForeignKey("cars.id"), index=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class SavedSearch(Base):
    __tablename__ = "saved_searches"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    filters_json: Mapped[dict] = mapped_column(JSON, nullable=False)
    notify_similar: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    notify_price_drop: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class RecentlyViewedCar(Base):
    __tablename__ = "recently_viewed_cars"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    car_id: Mapped[int] = mapped_column(ForeignKey("cars.id"), index=True, nullable=False)
    viewed_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class OwnerVerificationProfile(Base):
    __tablename__ = "owner_verification_profiles"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"), unique=True, index=True, nullable=False)
    level: Mapped[OwnerVerificationLevel] = mapped_column(
        SAEnum(OwnerVerificationLevel, values_callable=enum_values, native_enum=False),
        default=OwnerVerificationLevel.new_owner,
        nullable=False,
    )
    completed_bookings: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    average_rating: Mapped[float | None] = mapped_column(Float)
    cancellation_rate: Mapped[float] = mapped_column(Float, default=0, nullable=False)
    response_time_minutes: Mapped[int] = mapped_column(Integer, default=120, nullable=False)
    fraud_reports: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


class FleetCompany(Base):
    __tablename__ = "fleet_companies"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    company_name: Mapped[str] = mapped_column(String(180), nullable=False)
    tax_identifier: Mapped[str | None] = mapped_column(String(120))
    business_license_number: Mapped[str | None] = mapped_column(String(120))
    branches_json: Mapped[list | None] = mapped_column(JSON)
    pickup_offices_json: Mapped[list | None] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class FleetEmployee(Base):
    __tablename__ = "fleet_employees"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("fleet_companies.id"), index=True, nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    role_name: Mapped[str] = mapped_column(String(80), default="fleet_manager", nullable=False)
    active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class ModerationQueueItem(Base):
    __tablename__ = "moderation_queue_items"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    queue_type: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    entity_type: Mapped[str] = mapped_column(String(80), nullable=False)
    entity_id: Mapped[str | None] = mapped_column(String(80))
    priority: Mapped[str] = mapped_column(String(40), default="normal", nullable=False)
    status: Mapped[ModerationQueueStatus] = mapped_column(
        SAEnum(ModerationQueueStatus, values_callable=enum_values, native_enum=False),
        default=ModerationQueueStatus.open,
        nullable=False,
    )
    summary: Mapped[str] = mapped_column(String(255), nullable=False)
    metadata_json: Mapped[dict | None] = mapped_column(JSON)
    assigned_to: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime)


class SecurityEvent(Base):
    __tablename__ = "security_events"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), index=True)
    ip_address: Mapped[str | None] = mapped_column(String(80), index=True)
    event_type: Mapped[str] = mapped_column(String(100), nullable=False)
    severity: Mapped[SecurityEventSeverity] = mapped_column(
        SAEnum(SecurityEventSeverity, values_callable=enum_values, native_enum=False),
        default=SecurityEventSeverity.info,
        nullable=False,
    )
    device_fingerprint: Mapped[str | None] = mapped_column(String(180))
    metadata_json: Mapped[dict | None] = mapped_column(JSON)
    resolved: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class AdminImpersonationSession(Base):
    __tablename__ = "admin_impersonation_sessions"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    admin_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    target_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    read_only: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    status: Mapped[ImpersonationStatus] = mapped_column(
        SAEnum(ImpersonationStatus, values_callable=enum_values, native_enum=False),
        default=ImpersonationStatus.active,
        nullable=False,
    )
    started_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    ended_at: Mapped[datetime | None] = mapped_column(DateTime)
    last_action_at: Mapped[datetime | None] = mapped_column(DateTime)


class BlacklistEntry(Base):
    __tablename__ = "blacklist_entries"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    subject_type: Mapped[BlacklistSubjectType] = mapped_column(
        SAEnum(BlacklistSubjectType, values_callable=enum_values, native_enum=False),
        nullable=False,
    )
    value: Mapped[str] = mapped_column(String(255), index=True, nullable=False)
    normalized_value: Mapped[str] = mapped_column(String(255), index=True, nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_by: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime)


class NoShowRecord(Base):
    __tablename__ = "no_show_records"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    booking_id: Mapped[int] = mapped_column(ForeignKey("bookings.id"), index=True, nullable=False)
    renter_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    fee_cents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    status: Mapped[NoShowStatus] = mapped_column(
        SAEnum(NoShowStatus, values_callable=enum_values, native_enum=False),
        default=NoShowStatus.pending_review,
        nullable=False,
    )
    admin_review_required: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    marked_by: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    reason: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime)


class ExtraService(Base):
    __tablename__ = "extra_services"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    car_id: Mapped[int | None] = mapped_column(ForeignKey("cars.id"), index=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    service_type: Mapped[ExtraServiceType] = mapped_column(
        SAEnum(ExtraServiceType, values_callable=enum_values, native_enum=False),
        nullable=False,
    )
    price_cents: Mapped[int] = mapped_column(Integer, nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="MAD", nullable=False)
    available: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    rules: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class BookingExtra(Base):
    __tablename__ = "booking_extras"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    booking_id: Mapped[int] = mapped_column(ForeignKey("bookings.id"), index=True, nullable=False)
    extra_service_id: Mapped[int] = mapped_column(ForeignKey("extra_services.id"), index=True, nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    total_cents: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    booking: Mapped[Booking] = relationship(back_populates="booking_extras")


class ExtraDriver(Base):
    __tablename__ = "extra_drivers"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    booking_id: Mapped[int] = mapped_column(ForeignKey("bookings.id"), index=True, nullable=False)
    renter_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String(160), nullable=False)
    license_document_url: Mapped[str | None] = mapped_column(String(500))
    kyc_status: Mapped[KycStatus] = mapped_column(
        SAEnum(KycStatus, values_callable=enum_values, native_enum=False),
        default=KycStatus.pending,
        nullable=False,
    )
    fee_cents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    owner_approved: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    insurance_validated: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    status: Mapped[ExtraDriverStatus] = mapped_column(
        SAEnum(ExtraDriverStatus, values_callable=enum_values, native_enum=False),
        default=ExtraDriverStatus.pending,
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    booking: Mapped[Booking] = relationship(back_populates="extra_drivers")


class BusinessRentalAccount(Base):
    __tablename__ = "business_rental_accounts"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    company_name: Mapped[str] = mapped_column(String(180), nullable=False)
    tax_identifier: Mapped[str | None] = mapped_column(String(120))
    billing_email: Mapped[str] = mapped_column(String(255), nullable=False)
    monthly_invoice: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    corporate_discount_bps: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    status: Mapped[BusinessRentalStatus] = mapped_column(
        SAEnum(BusinessRentalStatus, values_callable=enum_values, native_enum=False),
        default=BusinessRentalStatus.pending_admin_approval,
        nullable=False,
    )
    approved_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    approved_at: Mapped[datetime | None] = mapped_column(DateTime)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class BusinessRentalEmployee(Base):
    __tablename__ = "business_rental_employees"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    account_id: Mapped[int] = mapped_column(ForeignKey("business_rental_accounts.id"), index=True, nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    role_name: Mapped[str] = mapped_column(String(80), default="employee", nullable=False)
    active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class LongTermRentalRequest(Base):
    __tablename__ = "long_term_rental_requests"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    booking_id: Mapped[int | None] = mapped_column(ForeignKey("bookings.id"), index=True)
    renter_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    car_id: Mapped[int] = mapped_column(ForeignKey("cars.id"), index=True, nullable=False)
    weekly_discount_bps: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    monthly_discount_bps: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    long_term_deposit_cents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    renewal_requested: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    maintenance_check_interval_days: Mapped[int] = mapped_column(Integer, default=30, nullable=False)
    status: Mapped[LongTermRentalStatus] = mapped_column(
        SAEnum(LongTermRentalStatus, values_callable=enum_values, native_enum=False),
        default=LongTermRentalStatus.requested,
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class SeasonalDemandSignal(Base):
    __tablename__ = "seasonal_demand_signals"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    city: Mapped[str] = mapped_column(String(120), index=True, nullable=False)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    signal_type: Mapped[DemandSignalType] = mapped_column(
        SAEnum(DemandSignalType, values_callable=enum_values, native_enum=False),
        nullable=False,
    )
    demand_index: Mapped[int] = mapped_column(Integer, default=50, nullable=False)
    price_multiplier: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)
    reason: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class PricingRecommendation(Base):
    __tablename__ = "pricing_recommendations"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    car_id: Mapped[int] = mapped_column(ForeignKey("cars.id"), index=True, nullable=False)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    recommendation_type: Mapped[str] = mapped_column(String(100), nullable=False)
    message: Mapped[str] = mapped_column(String(255), nullable=False)
    suggested_delta_percent: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    confidence: Mapped[int] = mapped_column(Integer, default=70, nullable=False)
    metadata_json: Mapped[dict | None] = mapped_column(JSON)
    active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class AvailabilityConflict(Base):
    __tablename__ = "availability_conflicts"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    car_id: Mapped[int] = mapped_column(ForeignKey("cars.id"), index=True, nullable=False)
    booking_id: Mapped[int | None] = mapped_column(ForeignKey("bookings.id"), index=True)
    conflict_type: Mapped[str] = mapped_column(String(100), nullable=False)
    severity: Mapped[str] = mapped_column(String(40), default="medium", nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    resolved: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class BookingTimelineEvent(Base):
    __tablename__ = "booking_timeline_events"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    booking_id: Mapped[int] = mapped_column(ForeignKey("bookings.id"), index=True, nullable=False)
    event_type: Mapped[str] = mapped_column(String(120), nullable=False)
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    actor_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    metadata_json: Mapped[dict | None] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    booking: Mapped[Booking] = relationship(back_populates="timeline_events")


class OwnerQualityMetric(Base):
    __tablename__ = "owner_quality_metrics"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"), unique=True, index=True, nullable=False)
    average_response_time_minutes: Mapped[int] = mapped_column(Integer, default=120, nullable=False)
    booking_approval_time_minutes: Mapped[int] = mapped_column(Integer, default=180, nullable=False)
    cancellation_rate: Mapped[float] = mapped_column(Float, default=0, nullable=False)
    acceptance_rate: Mapped[float] = mapped_column(Float, default=100, nullable=False)
    completed_trips: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    dispute_rate: Mapped[float] = mapped_column(Float, default=0, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


class RenterTrustBadge(Base):
    __tablename__ = "renter_trust_badges"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    renter_id: Mapped[int] = mapped_column(ForeignKey("users.id"), unique=True, index=True, nullable=False)
    level: Mapped[RenterTrustLevel] = mapped_column(
        SAEnum(RenterTrustLevel, values_callable=enum_values, native_enum=False),
        default=RenterTrustLevel.new_renter,
        nullable=False,
    )
    completed_bookings: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    damage_claims: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    late_returns: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    payment_issues: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    document_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


class SearchAlert(Base):
    __tablename__ = "search_alerts"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    filters_json: Mapped[dict] = mapped_column(JSON, nullable=False)
    email_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    push_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    price_drop_alert: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    availability_alert: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class OwnerPublicProfile(Base):
    __tablename__ = "owner_public_profiles"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"), unique=True, index=True, nullable=False)
    slug: Mapped[str] = mapped_column(String(160), unique=True, nullable=False)
    headline: Mapped[str | None] = mapped_column(String(180))
    display_public: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    verification_badge: Mapped[str] = mapped_column(String(80), default="verified_owner", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class ReasonCode(Base):
    __tablename__ = "reason_codes"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    code: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    category: Mapped[ReasonCodeCategory] = mapped_column(
        SAEnum(ReasonCodeCategory, values_callable=enum_values, native_enum=False),
        nullable=False,
    )
    label: Mapped[str] = mapped_column(String(180), nullable=False)
    required: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class ExportReport(Base):
    __tablename__ = "export_reports"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    report_type: Mapped[str] = mapped_column(String(80), nullable=False)
    format: Mapped[ExportReportFormat] = mapped_column(
        SAEnum(ExportReportFormat, values_callable=enum_values, native_enum=False),
        default=ExportReportFormat.csv,
        nullable=False,
    )
    status: Mapped[ExportReportStatus] = mapped_column(
        SAEnum(ExportReportStatus, values_callable=enum_values, native_enum=False),
        default=ExportReportStatus.queued,
        nullable=False,
    )
    requested_by: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    params_json: Mapped[dict | None] = mapped_column(JSON)
    file_url: Mapped[str | None] = mapped_column(String(500))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime)


class WebhookEndpoint(Base):
    __tablename__ = "webhook_endpoints"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    url: Mapped[str] = mapped_column(String(500), nullable=False)
    secret: Mapped[str | None] = mapped_column(String(255))
    events: Mapped[list] = mapped_column(JSON, nullable=False)
    active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_by: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class WebhookDelivery(Base):
    __tablename__ = "webhook_deliveries"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    endpoint_id: Mapped[int] = mapped_column(ForeignKey("webhook_endpoints.id"), index=True, nullable=False)
    event_type: Mapped[str] = mapped_column(String(120), nullable=False)
    payload_json: Mapped[dict] = mapped_column(JSON, nullable=False)
    status: Mapped[WebhookDeliveryStatus] = mapped_column(
        SAEnum(WebhookDeliveryStatus, values_callable=enum_values, native_enum=False),
        default=WebhookDeliveryStatus.pending,
        nullable=False,
    )
    attempts: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    response_code: Mapped[int | None] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    delivered_at: Mapped[datetime | None] = mapped_column(DateTime)


class MobileDevice(Base):
    __tablename__ = "mobile_devices"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    platform: Mapped[MobilePlatform] = mapped_column(
        SAEnum(MobilePlatform, values_callable=enum_values, native_enum=False),
        default=MobilePlatform.web,
        nullable=False,
    )
    device_token: Mapped[str] = mapped_column(String(500), nullable=False)
    device_name: Mapped[str | None] = mapped_column(String(160))
    app_version: Mapped[str | None] = mapped_column(String(40))
    push_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    last_seen_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class MobileSession(Base):
    __tablename__ = "mobile_sessions"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    device_id: Mapped[int | None] = mapped_column(ForeignKey("mobile_devices.id"), index=True)
    api_version: Mapped[str] = mapped_column(String(20), default="v1", nullable=False)
    app_version: Mapped[str | None] = mapped_column(String(40))
    active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    last_seen_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)



class BookingHandoverQr(Base):
    __tablename__ = "booking_handover_qrs"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    booking_id: Mapped[int] = mapped_column(ForeignKey("bookings.id"), index=True, nullable=False)
    token: Mapped[str] = mapped_column(String(120), unique=True, index=True, nullable=False)
    qr_payload: Mapped[dict] = mapped_column(JSON, nullable=False)
    status: Mapped[HandoverQrStatus] = mapped_column(
        SAEnum(HandoverQrStatus, values_callable=enum_values, native_enum=False),
        default=HandoverQrStatus.generated,
        nullable=False,
    )
    generated_by: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    scanned_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    contract_id: Mapped[int | None] = mapped_column(ForeignKey("rental_contracts.id"))
    inspection_id: Mapped[int | None] = mapped_column(ForeignKey("trip_inspections.id"))
    expires_at: Mapped[datetime | None] = mapped_column(DateTime)
    scanned_at: Mapped[datetime | None] = mapped_column(DateTime)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class RentalContractVersion(Base):
    __tablename__ = "rental_contract_versions"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    contract_id: Mapped[int] = mapped_column(ForeignKey("rental_contracts.id"), index=True, nullable=False)
    booking_id: Mapped[int] = mapped_column(ForeignKey("bookings.id"), index=True, nullable=False)
    version_number: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[ContractVersionStatus] = mapped_column(
        SAEnum(ContractVersionStatus, values_callable=enum_values, native_enum=False),
        default=ContractVersionStatus.draft,
        nullable=False,
    )
    pdf_url: Mapped[str] = mapped_column(String(500), nullable=False)
    content_json: Mapped[dict] = mapped_column(JSON, nullable=False)
    owner_signature: Mapped[str | None] = mapped_column(String(255))
    renter_signature: Mapped[str | None] = mapped_column(String(255))
    signed_by_owner_at: Mapped[datetime | None] = mapped_column(DateTime)
    signed_by_renter_at: Mapped[datetime | None] = mapped_column(DateTime)
    ip_address: Mapped[str | None] = mapped_column(String(80))
    created_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class VehicleIdentityCheck(Base):
    __tablename__ = "vehicle_identity_checks"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    car_id: Mapped[int] = mapped_column(ForeignKey("cars.id"), index=True, nullable=False)
    vin: Mapped[str | None] = mapped_column(String(64), index=True)
    license_plate: Mapped[str | None] = mapped_column(String(80), index=True)
    duplicate_vin_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    duplicate_plate_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    suspicious: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    status: Mapped[IdentityCheckStatus] = mapped_column(
        SAEnum(IdentityCheckStatus, values_callable=enum_values, native_enum=False),
        default=IdentityCheckStatus.clear,
        nullable=False,
    )
    admin_warning: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class VehiclePlateHistory(Base):
    __tablename__ = "vehicle_plate_history"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    car_id: Mapped[int] = mapped_column(ForeignKey("cars.id"), index=True, nullable=False)
    old_license_plate: Mapped[str | None] = mapped_column(String(80))
    new_license_plate: Mapped[str] = mapped_column(String(80), nullable=False)
    changed_by: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    reason: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class CancellationRecord(Base):
    __tablename__ = "cancellation_records"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    booking_id: Mapped[int] = mapped_column(ForeignKey("bookings.id"), index=True, nullable=False)
    actor_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    actor_type: Mapped[CancellationActorType] = mapped_column(
        SAEnum(CancellationActorType, values_callable=enum_values, native_enum=False),
        nullable=False,
    )
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    refund_cents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    penalty_cents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    compensation_coupon_code: Mapped[str | None] = mapped_column(String(64))
    owner_ranking_delta: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    renter_risk_delta: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class TripExtensionRequest(Base):
    __tablename__ = "trip_extension_requests"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    booking_id: Mapped[int] = mapped_column(ForeignKey("bookings.id"), index=True, nullable=False)
    requested_by: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    requested_end_date: Mapped[date] = mapped_column(Date, nullable=False)
    status: Mapped[TripExtensionStatus] = mapped_column(
        SAEnum(TripExtensionStatus, values_callable=enum_values, native_enum=False),
        default=TripExtensionStatus.requested,
        nullable=False,
    )
    extra_days: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    extra_price_cents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    extra_payment_required: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    contract_version_id: Mapped[int | None] = mapped_column(ForeignKey("rental_contract_versions.id"))
    owner_decision_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    decision_reason: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    decided_at: Mapped[datetime | None] = mapped_column(DateTime)


class EmergencyCase(Base):
    __tablename__ = "emergency_cases"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    booking_id: Mapped[int] = mapped_column(ForeignKey("bookings.id"), index=True, nullable=False)
    renter_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    emergency_type: Mapped[EmergencyType] = mapped_column(
        SAEnum(EmergencyType, values_callable=enum_values, native_enum=False),
        nullable=False,
    )
    status: Mapped[EmergencyStatus] = mapped_column(
        SAEnum(EmergencyStatus, values_callable=enum_values, native_enum=False),
        default=EmergencyStatus.open,
        nullable=False,
    )
    latitude: Mapped[float | None] = mapped_column(Float)
    longitude: Mapped[float | None] = mapped_column(Float)
    instructions: Mapped[str] = mapped_column(Text, nullable=False)
    support_ticket_id: Mapped[int | None] = mapped_column(ForeignKey("support_tickets.id"))
    metadata_json: Mapped[dict | None] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime)


class LostItemReport(Base):
    __tablename__ = "lost_item_reports"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    booking_id: Mapped[int] = mapped_column(ForeignKey("bookings.id"), index=True, nullable=False)
    reported_by: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    renter_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    item_name: Mapped[str] = mapped_column(String(160), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    status: Mapped[LostItemStatus] = mapped_column(
        SAEnum(LostItemStatus, values_callable=enum_values, native_enum=False),
        default=LostItemStatus.reported,
        nullable=False,
    )
    delivery_fee_cents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    matched_report_id: Mapped[int | None] = mapped_column(ForeignKey("lost_item_reports.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    closed_at: Mapped[datetime | None] = mapped_column(DateTime)


class VehicleReplacementOffer(Base):
    __tablename__ = "vehicle_replacement_offers"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    booking_id: Mapped[int] = mapped_column(ForeignKey("bookings.id"), index=True, nullable=False)
    original_car_id: Mapped[int] = mapped_column(ForeignKey("cars.id"), index=True, nullable=False)
    replacement_car_id: Mapped[int] = mapped_column(ForeignKey("cars.id"), index=True, nullable=False)
    proposed_by: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    status: Mapped[ReplacementOfferStatus] = mapped_column(
        SAEnum(ReplacementOfferStatus, values_callable=enum_values, native_enum=False),
        default=ReplacementOfferStatus.proposed,
        nullable=False,
    )
    price_difference_cents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    refund_cents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    admin_forced: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    renter_decision_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    decided_at: Mapped[datetime | None] = mapped_column(DateTime)


class ReviewReport(Base):
    __tablename__ = "review_reports"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    review_id: Mapped[int] = mapped_column(ForeignKey("reviews.id"), index=True, nullable=False)
    reported_by: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    reason: Mapped[str] = mapped_column(String(180), nullable=False)
    status: Mapped[ModerationQueueStatus] = mapped_column(
        SAEnum(ModerationQueueStatus, values_callable=enum_values, native_enum=False),
        default=ModerationQueueStatus.open,
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class PriceTransparencySnapshot(Base):
    __tablename__ = "price_transparency_snapshots"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    booking_id: Mapped[int] = mapped_column(ForeignKey("bookings.id"), unique=True, index=True, nullable=False)
    daily_rate_cents: Mapped[int] = mapped_column(Integer, nullable=False)
    days: Mapped[int] = mapped_column(Integer, nullable=False)
    insurance_cents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    delivery_fee_cents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    extra_driver_fee_cents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    service_fee_cents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    tax_cents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    discount_cents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    deposit_cents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    total_pay_now_cents: Mapped[int] = mapped_column(Integer, nullable=False)
    deposit_held_separately: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class VehicleCalendarSync(Base):
    __tablename__ = "vehicle_calendar_syncs"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    car_id: Mapped[int] = mapped_column(ForeignKey("cars.id"), index=True, nullable=False)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    provider: Mapped[CalendarSyncProvider] = mapped_column(
        SAEnum(CalendarSyncProvider, values_callable=enum_values, native_enum=False),
        default=CalendarSyncProvider.ical,
        nullable=False,
    )
    export_url: Mapped[str | None] = mapped_column(String(500))
    external_calendar_url: Mapped[str | None] = mapped_column(String(500))
    last_synced_at: Mapped[datetime | None] = mapped_column(DateTime)
    active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class OwnerChecklistItem(Base):
    __tablename__ = "owner_checklist_items"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    car_id: Mapped[int] = mapped_column(ForeignKey("cars.id"), index=True, nullable=False)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    key: Mapped[str] = mapped_column(String(120), nullable=False)
    label: Mapped[str] = mapped_column(String(180), nullable=False)
    completed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime)


class VehicleQualityScore(Base):
    __tablename__ = "vehicle_quality_scores"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    car_id: Mapped[int] = mapped_column(ForeignKey("cars.id"), unique=True, index=True, nullable=False)
    score: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    photo_score: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    description_score: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    document_score: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    owner_score: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    price_score: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    cancellation_score: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    completed_trip_score: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


class VehicleEligibilityRule(Base):
    __tablename__ = "vehicle_eligibility_rules"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    car_id: Mapped[int | None] = mapped_column(ForeignKey("cars.id"), index=True)
    category: Mapped[str | None] = mapped_column(String(80), index=True)
    min_account_age_days: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    min_driver_age: Mapped[int] = mapped_column(Integer, default=18, nullable=False)
    min_completed_bookings: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    min_trust_score: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    required_license_type: Mapped[str | None] = mapped_column(String(80))
    higher_deposit_bps: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class OwnerPayout(Base):
    __tablename__ = "owner_payouts"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    booking_id: Mapped[int] = mapped_column(ForeignKey("bookings.id"), index=True, nullable=False)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    amount_cents: Mapped[int] = mapped_column(Integer, nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="MAD", nullable=False)
    status: Mapped[OwnerPayoutStatus] = mapped_column(
        SAEnum(OwnerPayoutStatus, values_callable=enum_values, native_enum=False),
        default=OwnerPayoutStatus.pending,
        nullable=False,
    )
    hold_reason: Mapped[str | None] = mapped_column(Text)
    admin_approved_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    scheduled_at: Mapped[datetime | None] = mapped_column(DateTime)
    paid_at: Mapped[datetime | None] = mapped_column(DateTime)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class PlatformHealthSnapshot(Base):
    __tablename__ = "platform_health_snapshots"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    api_status: Mapped[str] = mapped_column(String(40), default="ok", nullable=False)
    database_status: Mapped[str] = mapped_column(String(40), default="ok", nullable=False)
    payment_provider_status: Mapped[str] = mapped_column(String(40), default="ok", nullable=False)
    queue_worker_status: Mapped[str] = mapped_column(String(40), default="unknown", nullable=False)
    email_sms_status: Mapped[str] = mapped_column(String(40), default="unknown", nullable=False)
    failed_jobs: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    slow_endpoints: Mapped[list | None] = mapped_column(JSON)
    error_rate_percent: Mapped[float] = mapped_column(Float, default=0, nullable=False)
    metadata_json: Mapped[dict | None] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class FeatureFlag(Base):
    __tablename__ = "feature_flags"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    key: Mapped[str] = mapped_column(String(120), unique=True, index=True, nullable=False)
    label: Mapped[str] = mapped_column(String(180), nullable=False)
    status: Mapped[FeatureFlagStatus] = mapped_column(
        SAEnum(FeatureFlagStatus, values_callable=enum_values, native_enum=False),
        default=FeatureFlagStatus.enabled,
        nullable=False,
    )
    rules_json: Mapped[dict | None] = mapped_column(JSON)
    updated_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


class TermsAcceptance(Base):
    __tablename__ = "terms_acceptances"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    terms_version: Mapped[str] = mapped_column(String(80), nullable=False)
    ip_address: Mapped[str | None] = mapped_column(String(80))
    user_agent: Mapped[str | None] = mapped_column(String(255))
    accepted_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    requires_reacceptance: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class PrivacyRequest(Base):
    __tablename__ = "privacy_requests"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    request_type: Mapped[str] = mapped_column(String(80), nullable=False)
    status: Mapped[PrivacyRequestStatus] = mapped_column(
        SAEnum(PrivacyRequestStatus, values_callable=enum_values, native_enum=False),
        default=PrivacyRequestStatus.requested,
        nullable=False,
    )
    export_url: Mapped[str | None] = mapped_column(String(500))
    notes: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime)


class NotificationPreference(Base):
    __tablename__ = "notification_preferences"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), unique=True, index=True, nullable=False)
    email_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    sms_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    push_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    marketing_enabled: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    document_visibility: Mapped[str] = mapped_column(String(40), default="private", nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


class AdminSimulation(Base):
    __tablename__ = "admin_simulations"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    created_by: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    scenario_name: Mapped[str] = mapped_column(String(180), nullable=False)
    inputs_json: Mapped[dict] = mapped_column(JSON, nullable=False)
    results_json: Mapped[dict] = mapped_column(JSON, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class SeoLandingPage(Base):
    __tablename__ = "seo_landing_pages"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    slug: Mapped[str] = mapped_column(String(160), unique=True, index=True, nullable=False)
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    city: Mapped[str | None] = mapped_column(String(120), index=True)
    category: Mapped[str | None] = mapped_column(String(120), index=True)
    airport_name: Mapped[str | None] = mapped_column(String(180))
    meta_description: Mapped[str | None] = mapped_column(String(255))
    hero_copy: Mapped[str] = mapped_column(Text, nullable=False)
    active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class TaxRule(Base):
    __tablename__ = "tax_rules"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    country: Mapped[str] = mapped_column(String(120), nullable=False)
    region: Mapped[str | None] = mapped_column(String(120))
    tax_name: Mapped[str] = mapped_column(String(120), nullable=False)
    rate_bps: Mapped[int] = mapped_column(Integer, nullable=False)
    active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class CmsPage(Base):
    __tablename__ = "cms_pages"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    slug: Mapped[str] = mapped_column(String(120), unique=True, index=True, nullable=False)
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(40), default="draft", nullable=False)
    updated_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


class GeoMarket(Base):
    __tablename__ = "geo_markets"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    country: Mapped[str] = mapped_column(String(120), nullable=False)
    city: Mapped[str] = mapped_column(String(120), nullable=False)
    airport_name: Mapped[str | None] = mapped_column(String(180))
    train_station_name: Mapped[str | None] = mapped_column(String(180))
    zones_json: Mapped[list | None] = mapped_column(JSON)
    languages_json: Mapped[list | None] = mapped_column(JSON)
    currency: Mapped[str] = mapped_column(String(3), default="MAD", nullable=False)
    active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class VehicleCategory(Base):
    __tablename__ = "vehicle_categories"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    slug: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    feature_schema: Mapped[dict | None] = mapped_column(JSON)
    active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class DamagePhotoComparison(Base):
    __tablename__ = "damage_photo_comparisons"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    booking_id: Mapped[int] = mapped_column(ForeignKey("bookings.id"), index=True, nullable=False)
    pickup_inspection_id: Mapped[int | None] = mapped_column(ForeignKey("trip_inspections.id"))
    return_inspection_id: Mapped[int | None] = mapped_column(ForeignKey("trip_inspections.id"))
    before_photo_urls: Mapped[list | None] = mapped_column(JSON)
    after_photo_urls: Mapped[list | None] = mapped_column(JSON)
    ai_findings_json: Mapped[dict | None] = mapped_column(JSON)
    new_scratches_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    new_dents_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    new_damage_detected: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    owner_confirmed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    renter_disputed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    admin_review_notes: Mapped[str | None] = mapped_column(Text)
    status: Mapped[DamagePhotoComparisonStatus] = mapped_column(
        SAEnum(DamagePhotoComparisonStatus, values_callable=enum_values, native_enum=False),
        default=DamagePhotoComparisonStatus.pending_ai_review,
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime)


class DocumentOcrVerification(Base):
    __tablename__ = "document_ocr_verifications"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    document_id: Mapped[int] = mapped_column(ForeignKey("verification_documents.id"), unique=True, index=True, nullable=False)
    extracted_name: Mapped[str | None] = mapped_column(String(180))
    extracted_license_number: Mapped[str | None] = mapped_column(String(120))
    extracted_expiration_date: Mapped[date | None] = mapped_column(Date)
    blurry_document: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    fake_document_suspected: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    reused_document_suspected: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    confidence_score: Mapped[float] = mapped_column(Float, default=0, nullable=False)
    autofill_profile_json: Mapped[dict | None] = mapped_column(JSON)
    raw_ocr_json: Mapped[dict | None] = mapped_column(JSON)
    status: Mapped[DocumentOcrStatus] = mapped_column(
        SAEnum(DocumentOcrStatus, values_callable=enum_values, native_enum=False),
        default=DocumentOcrStatus.extracted,
        nullable=False,
    )
    reviewed_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime)


class KeyHandoverRecord(Base):
    __tablename__ = "key_handover_records"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    booking_id: Mapped[int] = mapped_column(ForeignKey("bookings.id"), unique=True, index=True, nullable=False)
    owner_confirmed_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    owner_confirmed_at: Mapped[datetime | None] = mapped_column(DateTime)
    renter_confirmed_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    renter_confirmed_at: Mapped[datetime | None] = mapped_column(DateTime)
    returned_confirmed_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    returned_confirmed_at: Mapped[datetime | None] = mapped_column(DateTime)
    lost_key_reported: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    lost_key_fee_cents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    spare_key_status: Mapped[str | None] = mapped_column(String(80))
    admin_dispute_required: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    status: Mapped[KeyHandoverStatus] = mapped_column(
        SAEnum(KeyHandoverStatus, values_callable=enum_values, native_enum=False),
        default=KeyHandoverStatus.pending,
        nullable=False,
    )
    notes: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


class VehicleCleanlinessScore(Base):
    __tablename__ = "vehicle_cleanliness_scores"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    booking_id: Mapped[int] = mapped_column(ForeignKey("bookings.id"), index=True, nullable=False)
    inspection_id: Mapped[int | None] = mapped_column(ForeignKey("trip_inspections.id"))
    interior_score: Mapped[int] = mapped_column(Integer, default=5, nullable=False)
    exterior_score: Mapped[int] = mapped_column(Integer, default=5, nullable=False)
    smell_or_smoke_report: Mapped[str | None] = mapped_column(Text)
    trash_left: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    photo_urls: Mapped[list | None] = mapped_column(JSON)
    cleaning_fee_requested_cents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    owner_photo_proof_urls: Mapped[list | None] = mapped_column(JSON)
    admin_approved: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    status: Mapped[PolicyViolationStatus] = mapped_column(
        SAEnum(PolicyViolationStatus, values_callable=enum_values, native_enum=False),
        default=PolicyViolationStatus.reported,
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class VehicleUsagePolicy(Base):
    __tablename__ = "vehicle_usage_policies"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    car_id: Mapped[int] = mapped_column(ForeignKey("cars.id"), unique=True, index=True, nullable=False)
    smoking_allowed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    pets_allowed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    cleaning_penalty_cents: Mapped[int] = mapped_column(Integer, default=50000, nullable=False)
    violation_fee_cents: Mapped[int] = mapped_column(Integer, default=75000, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text)
    updated_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


class PolicyViolationReport(Base):
    __tablename__ = "policy_violation_reports"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    booking_id: Mapped[int] = mapped_column(ForeignKey("bookings.id"), index=True, nullable=False)
    car_id: Mapped[int] = mapped_column(ForeignKey("cars.id"), index=True, nullable=False)
    reporter_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    violation_type: Mapped[PolicyViolationType] = mapped_column(
        SAEnum(PolicyViolationType, values_callable=enum_values, native_enum=False),
        nullable=False,
    )
    evidence_urls: Mapped[list | None] = mapped_column(JSON)
    requested_fee_cents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    renter_response: Mapped[str | None] = mapped_column(Text)
    admin_decision: Mapped[str | None] = mapped_column(Text)
    status: Mapped[PolicyViolationStatus] = mapped_column(
        SAEnum(PolicyViolationStatus, values_callable=enum_values, native_enum=False),
        default=PolicyViolationStatus.reported,
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime)


class TrafficFineReport(Base):
    __tablename__ = "traffic_fine_reports"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    booking_id: Mapped[int] = mapped_column(ForeignKey("bookings.id"), index=True, nullable=False)
    fine_type: Mapped[TrafficFineType] = mapped_column(
        SAEnum(TrafficFineType, values_callable=enum_values, native_enum=False),
        nullable=False,
    )
    fine_date: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    amount_cents: Mapped[int] = mapped_column(Integer, nullable=False)
    proof_urls: Mapped[list | None] = mapped_column(JSON)
    renter_charged: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    renter_disputed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    payment_status: Mapped[PaymentStatus] = mapped_column(
        SAEnum(PaymentStatus, values_callable=enum_values, native_enum=False),
        default=PaymentStatus.pending,
        nullable=False,
    )
    status: Mapped[ChargeReviewStatus] = mapped_column(
        SAEnum(ChargeReviewStatus, values_callable=enum_values, native_enum=False),
        default=ChargeReviewStatus.reported,
        nullable=False,
    )
    admin_verified_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    admin_verified_at: Mapped[datetime | None] = mapped_column(DateTime)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class TollFeeReport(Base):
    __tablename__ = "toll_fee_reports"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    booking_id: Mapped[int] = mapped_column(ForeignKey("bookings.id"), index=True, nullable=False)
    amount_cents: Mapped[int] = mapped_column(Integer, nullable=False)
    route_label: Mapped[str | None] = mapped_column(String(180))
    proof_urls: Mapped[list | None] = mapped_column(JSON)
    disputed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    admin_review_required: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    payment_status: Mapped[PaymentStatus] = mapped_column(
        SAEnum(PaymentStatus, values_callable=enum_values, native_enum=False),
        default=PaymentStatus.pending,
        nullable=False,
    )
    status: Mapped[ChargeReviewStatus] = mapped_column(
        SAEnum(ChargeReviewStatus, values_callable=enum_values, native_enum=False),
        default=ChargeReviewStatus.reported,
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime)


class AccidentReport(Base):
    __tablename__ = "accident_reports"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    booking_id: Mapped[int] = mapped_column(ForeignKey("bookings.id"), index=True, nullable=False)
    reporter_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    photo_urls: Mapped[list | None] = mapped_column(JSON)
    police_report_url: Mapped[str | None] = mapped_column(String(500))
    insurance_report_url: Mapped[str | None] = mapped_column(String(500))
    emergency_contact: Mapped[str | None] = mapped_column(String(180))
    insurance_claim_id: Mapped[str | None] = mapped_column(String(120))
    vehicle_marked_unavailable: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    status: Mapped[AccidentReportStatus] = mapped_column(
        SAEnum(AccidentReportStatus, values_callable=enum_values, native_enum=False),
        default=AccidentReportStatus.reported,
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime)


class VehicleImmobilizationRecord(Base):
    __tablename__ = "vehicle_immobilization_records"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    car_id: Mapped[int] = mapped_column(ForeignKey("cars.id"), index=True, nullable=False)
    status: Mapped[VehicleImmobilizationStatus] = mapped_column(
        SAEnum(VehicleImmobilizationStatus, values_callable=enum_values, native_enum=False),
        nullable=False,
    )
    active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    started_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    resolved_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    started_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime)


class SmartFraudRule(Base):
    __tablename__ = "smart_fraud_rules"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(180), nullable=False)
    conditions_json: Mapped[dict] = mapped_column(JSON, nullable=False)
    action: Mapped[FraudRuleAction] = mapped_column(
        SAEnum(FraudRuleAction, values_callable=enum_values, native_enum=False),
        nullable=False,
    )
    active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class InternalAdminNote(Base):
    __tablename__ = "internal_admin_notes"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    entity_type: Mapped[str] = mapped_column(String(80), index=True, nullable=False)
    entity_id: Mapped[str] = mapped_column(String(80), index=True, nullable=False)
    note: Mapped[str] = mapped_column(Text, nullable=False)
    created_by: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    private: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class UserReport(Base):
    __tablename__ = "user_reports"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    reporter_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    reported_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), index=True)
    booking_id: Mapped[int | None] = mapped_column(ForeignKey("bookings.id"), index=True)
    report_type: Mapped[UserReportType] = mapped_column(
        SAEnum(UserReportType, values_callable=enum_values, native_enum=False),
        nullable=False,
    )
    description: Mapped[str] = mapped_column(Text, nullable=False)
    evidence_urls: Mapped[list | None] = mapped_column(JSON)
    status: Mapped[UserReportStatus] = mapped_column(
        SAEnum(UserReportStatus, values_callable=enum_values, native_enum=False),
        default=UserReportStatus.submitted,
        nullable=False,
    )
    admin_notes: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime)


class VehicleSafetyChecklist(Base):
    __tablename__ = "vehicle_safety_checklists"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    car_id: Mapped[int] = mapped_column(ForeignKey("cars.id"), unique=True, index=True, nullable=False)
    brakes: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    lights: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    tires: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    seat_belts: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    air_conditioning: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    engine_warning_lights: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    spare_tire: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    documents: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    insurance: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    completed_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    completed_at: Mapped[datetime | None] = mapped_column(DateTime)
    notes: Mapped[str | None] = mapped_column(Text)


class BookingRiskAssessment(Base):
    __tablename__ = "booking_risk_assessments"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    booking_id: Mapped[int] = mapped_column(ForeignKey("bookings.id"), unique=True, index=True, nullable=False)
    risk_label: Mapped[BookingRiskLabel] = mapped_column(
        SAEnum(BookingRiskLabel, values_callable=enum_values, native_enum=False),
        default=BookingRiskLabel.low_risk,
        nullable=False,
    )
    score: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    factors_json: Mapped[dict | None] = mapped_column(JSON)
    manual_review_required: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


class EducationArticle(Base):
    __tablename__ = "education_articles"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    audience: Mapped[EducationAudience] = mapped_column(
        SAEnum(EducationAudience, values_callable=enum_values, native_enum=False),
        nullable=False,
    )
    slug: Mapped[str] = mapped_column(String(160), unique=True, index=True, nullable=False)
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    section: Mapped[str] = mapped_column(String(120), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class AdminAnnouncement(Base):
    __tablename__ = "admin_announcements"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    target: Mapped[AnnouncementTarget] = mapped_column(
        SAEnum(AnnouncementTarget, values_callable=enum_values, native_enum=False),
        default=AnnouncementTarget.all_users,
        nullable=False,
    )
    city: Mapped[str | None] = mapped_column(String(120), index=True)
    active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    sent_at: Mapped[datetime | None] = mapped_column(DateTime)


class CommissionExperiment(Base):
    __tablename__ = "commission_experiments"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(180), nullable=False)
    city: Mapped[str | None] = mapped_column(String(120), index=True)
    vehicle_category: Mapped[str | None] = mapped_column(String(120), index=True)
    owner_segment: Mapped[str | None] = mapped_column(String(120))
    commission_bps: Mapped[int] = mapped_column(Integer, nullable=False)
    active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    starts_at: Mapped[datetime | None] = mapped_column(DateTime)
    ends_at: Mapped[datetime | None] = mapped_column(DateTime)
    created_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class VehicleImportJob(Base):
    __tablename__ = "vehicle_import_jobs"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    import_type: Mapped[str] = mapped_column(String(80), default="csv", nullable=False)
    source_file_url: Mapped[str | None] = mapped_column(String(500))
    total_rows: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    processed_rows: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    failed_rows: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    status: Mapped[ImportJobStatus] = mapped_column(
        SAEnum(ImportJobStatus, values_callable=enum_values, native_enum=False),
        default=ImportJobStatus.queued,
        nullable=False,
    )
    result_json: Mapped[dict | None] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime)


class DatabaseBackup(Base):
    __tablename__ = "database_backups"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    created_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    status: Mapped[BackupStatus] = mapped_column(
        SAEnum(BackupStatus, values_callable=enum_values, native_enum=False),
        default=BackupStatus.queued,
        nullable=False,
    )
    backup_url: Mapped[str | None] = mapped_column(String(500))
    size_bytes: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    health_status: Mapped[str] = mapped_column(String(80), default="unknown", nullable=False)
    scheduled: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime)
    restored_at: Mapped[datetime | None] = mapped_column(DateTime)
