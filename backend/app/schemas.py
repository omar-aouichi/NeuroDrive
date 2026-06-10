import re
from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def normalize_email_value(value: str) -> str:
    email = value.strip().lower()
    if len(email) > 255 or not EMAIL_PATTERN.fullmatch(email):
        raise ValueError("Enter a valid email address")
    return email


from app.models import (
    BookingStatus,
    CertificationStatus,
    DisputeStatus,
    DocumentKind,
    DocumentStatus,
    FraudSeverity,
    KycStatus,
    NotificationChannel,
    PaymentStatus,
    TicketStatus,
    UserAccountState,
    UserRole,
    VehicleStatus,
    WalletTransactionKind,
)


class UserCreate(BaseModel):
    email: str = Field(max_length=255)
    password: str = Field(min_length=8, max_length=128)
    full_name: str = Field(min_length=2, max_length=140)
    phone: str | None = Field(default=None, max_length=40)
    role: UserRole

    @field_validator("email")
    @classmethod
    def normalize_email(cls, email: str) -> str:
        return normalize_email_value(email)

    @field_validator("role")
    @classmethod
    def role_must_be_public(cls, role: UserRole) -> UserRole:
        if role in {UserRole.admin, UserRole.super_admin}:
            raise ValueError("Admin users are created through the seed command")
        return role


class LoginRequest(BaseModel):
    email: str = Field(max_length=255)
    password: str

    @field_validator("email")
    @classmethod
    def normalize_email(cls, email: str) -> str:
        return normalize_email_value(email)


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    full_name: str
    phone: str | None
    role: UserRole
    avatar_url: str | None
    bio: str | None
    created_at: datetime


class UserUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=140)
    phone: str | None = Field(default=None, max_length=40)
    avatar_url: str | None = Field(default=None, max_length=500)
    bio: str | None = Field(default=None, max_length=1200)


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserRead


class CertificationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    owner_id: int
    document_name: str
    issuing_authority: str
    certificate_number: str
    file_url: str | None
    status: CertificationStatus
    submitted_at: datetime
    verified_at: datetime | None
    rejection_reason: str | None


class CertificationDecision(BaseModel):
    status: CertificationStatus
    rejection_reason: str | None = Field(default=None, max_length=1000)

    @field_validator("status")
    @classmethod
    def status_must_be_decision(cls, status: CertificationStatus) -> CertificationStatus:
        if status == CertificationStatus.pending:
            raise ValueError("Use verified or rejected for admin decisions")
        return status


class CarBase(BaseModel):
    make: str = Field(min_length=1, max_length=80)
    model: str = Field(min_length=1, max_length=80)
    year: int = Field(ge=1990, le=2100)
    category: str = Field(default="sedan", max_length=60)
    location_city: str = Field(min_length=1, max_length=120)
    location_country: str = Field(default="Morocco", max_length=120)
    pickup_address: str = Field(min_length=3, max_length=255)
    latitude: float | None = None
    longitude: float | None = None
    daily_rate_cents: int = Field(gt=0)
    currency: str = Field(default="USD", min_length=3, max_length=3)
    seats: int = Field(default=5, ge=1, le=12)
    transmission: str = Field(default="automatic", max_length=40)
    electric: bool = False
    autonomy_score: int = Field(default=82, ge=0, le=100)
    image_url: str | None = Field(default=None, max_length=500)
    description: str | None = Field(default=None, max_length=1600)
    availability_start: date
    availability_end: date

    @field_validator("availability_end")
    @classmethod
    def end_must_follow_start(cls, value: date, info) -> date:
        start = info.data.get("availability_start")
        if start and value < start:
            raise ValueError("availability_end must be on or after availability_start")
        return value


class CarCreate(CarBase):
    pass


class CarUpdate(BaseModel):
    make: str | None = Field(default=None, min_length=1, max_length=80)
    model: str | None = Field(default=None, min_length=1, max_length=80)
    year: int | None = Field(default=None, ge=1990, le=2100)
    category: str | None = Field(default=None, max_length=60)
    location_city: str | None = Field(default=None, min_length=1, max_length=120)
    location_country: str | None = Field(default=None, max_length=120)
    pickup_address: str | None = Field(default=None, min_length=3, max_length=255)
    latitude: float | None = None
    longitude: float | None = None
    daily_rate_cents: int | None = Field(default=None, gt=0)
    currency: str | None = Field(default=None, min_length=3, max_length=3)
    seats: int | None = Field(default=None, ge=1, le=12)
    transmission: str | None = Field(default=None, max_length=40)
    electric: bool | None = None
    autonomy_score: int | None = Field(default=None, ge=0, le=100)
    image_url: str | None = Field(default=None, max_length=500)
    description: str | None = Field(default=None, max_length=1600)
    availability_start: date | None = None
    availability_end: date | None = None
    is_active: bool | None = None


class CarRead(CarBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    owner_id: int
    is_active: bool
    created_at: datetime
    owner_name: str | None = None
    certification_status: CertificationStatus | None = None
    average_rating: float | None = None
    review_count: int = 0


class BookingCreate(BaseModel):
    car_id: int
    start_date: date
    end_date: date

    @field_validator("end_date")
    @classmethod
    def end_after_start(cls, value: date, info) -> date:
        start = info.data.get("start_date")
        if start and value < start:
            raise ValueError("end_date must be on or after start_date")
        return value


class BookingRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    car_id: int
    renter_id: int
    start_date: date
    end_date: date
    total_cents: int
    status: BookingStatus
    created_at: datetime
    car: CarRead | None = None


class PaymentCreate(BaseModel):
    booking_id: int


class PaymentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    booking_id: int
    renter_id: int
    amount_cents: int
    currency: str
    provider: str
    provider_payment_id: str | None
    provider_client_secret: str | None
    checkout_url: str | None
    status: PaymentStatus
    created_at: datetime
    paid_at: datetime | None


class ReviewCreate(BaseModel):
    booking_id: int
    rating: int = Field(ge=1, le=5)
    comment: str = Field(min_length=4, max_length=1600)


class ReviewRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    booking_id: int
    car_id: int
    reviewer_id: int
    rating: int
    comment: str
    created_at: datetime
    reviewer_name: str | None = None


class DashboardSummary(BaseModel):
    users: int
    owners: int
    renters: int
    vehicles: int
    bookings: int
    gross_revenue_cents: int
    open_tickets: int
    open_disputes: int
    high_risk_signals: int
    pending_kyc: int
    pending_vehicle_approvals: int


class UserTrustProfileRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    account_state: UserAccountState
    email_verified: bool
    phone_verified: bool
    device_verified: bool
    two_factor_enabled: bool
    risk_score: int
    risk_level: str
    last_login_ip: str | None
    last_login_country: str | None
    failed_login_count: int
    updated_at: datetime


class UserTrustProfileUpdate(BaseModel):
    account_state: UserAccountState | None = None
    email_verified: bool | None = None
    phone_verified: bool | None = None
    device_verified: bool | None = None
    two_factor_enabled: bool | None = None
    risk_score: int | None = Field(default=None, ge=0, le=100)
    risk_level: str | None = Field(default=None, max_length=40)
    last_login_ip: str | None = Field(default=None, max_length=80)
    last_login_country: str | None = Field(default=None, max_length=80)
    failed_login_count: int | None = Field(default=None, ge=0)


class KycCaseCreate(BaseModel):
    provider: str = Field(default="manual_review", max_length=80)
    notes: str | None = Field(default=None, max_length=2000)


class KycCaseRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    status: KycStatus
    provider: str
    score: int
    notes: str | None
    rejection_reason: str | None
    submitted_at: datetime
    decided_at: datetime | None
    decided_by: int | None


class KycDecision(BaseModel):
    status: KycStatus
    score: int = Field(default=85, ge=0, le=100)
    rejection_reason: str | None = Field(default=None, max_length=1200)

    @field_validator("status")
    @classmethod
    def status_must_be_final(cls, status: KycStatus) -> KycStatus:
        if status not in {KycStatus.approved, KycStatus.rejected}:
            raise ValueError("Use approved or rejected for KYC decisions")
        return status


class VerificationDocumentCreate(BaseModel):
    kind: DocumentKind
    file_url: str | None = Field(default=None, max_length=500)
    car_id: int | None = None
    external_reference: str | None = Field(default=None, max_length=180)
    metadata_json: dict | None = None
    expires_at: date | None = None


class VerificationDocumentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int | None
    car_id: int | None
    kind: DocumentKind
    status: DocumentStatus
    file_url: str | None
    external_reference: str | None
    metadata_json: dict | None
    rejection_reason: str | None
    expires_at: date | None
    created_at: datetime
    reviewed_at: datetime | None
    reviewed_by: int | None


class DocumentDecision(BaseModel):
    status: DocumentStatus
    rejection_reason: str | None = Field(default=None, max_length=1200)

    @field_validator("status")
    @classmethod
    def status_must_be_final(cls, status: DocumentStatus) -> DocumentStatus:
        if status not in {DocumentStatus.approved, DocumentStatus.rejected, DocumentStatus.expired}:
            raise ValueError("Use approved, rejected, or expired")
        return status


class VehicleOperationalProfileUpsert(BaseModel):
    trim: str | None = Field(default=None, max_length=120)
    vin: str | None = Field(default=None, max_length=64)
    registration_number: str | None = Field(default=None, max_length=120)
    license_plate: str | None = Field(default=None, max_length=80)
    fuel_type: str | None = Field(default=None, max_length=60)
    engine_size: str | None = Field(default=None, max_length=60)
    horsepower: int | None = Field(default=None, ge=0)
    mileage: int | None = Field(default=None, ge=0)
    doors: int | None = Field(default=None, ge=1, le=8)
    color: str | None = Field(default=None, max_length=80)
    features: list | None = None
    safety_features: list | None = None
    gps_available: bool = False
    insurance_details: dict | None = None
    maintenance_history: list | None = None
    inspection_records: list | None = None
    rental_rules: str | None = Field(default=None, max_length=4000)
    pickup_instructions: str | None = Field(default=None, max_length=3000)
    cancellation_policy: str | None = Field(default=None, max_length=3000)
    delivery_options: dict | None = None
    media: dict | None = None
    tour_url: str | None = Field(default=None, max_length=500)
    instant_booking: bool = False
    dynamic_pricing_enabled: bool = False
    min_notice_hours: int = Field(default=12, ge=0, le=720)
    buffer_hours: int = Field(default=2, ge=0, le=168)
    status: VehicleStatus = VehicleStatus.pending_approval


class VehicleOperationalProfileRead(VehicleOperationalProfileUpsert):
    model_config = ConfigDict(from_attributes=True)

    id: int
    car_id: int
    approved_by: int | None
    approved_at: datetime | None
    rejection_reason: str | None
    updated_at: datetime


class VehicleDecision(BaseModel):
    status: VehicleStatus
    rejection_reason: str | None = Field(default=None, max_length=1200)

    @field_validator("status")
    @classmethod
    def status_must_be_decision(cls, status: VehicleStatus) -> VehicleStatus:
        if status not in {VehicleStatus.approved, VehicleStatus.rejected, VehicleStatus.suspended, VehicleStatus.active}:
            raise ValueError("Use approved, rejected, suspended, or active")
        return status


class DynamicPricingRuleCreate(BaseModel):
    car_id: int | None = None
    name: str = Field(min_length=2, max_length=160)
    rule_type: str = Field(default="demand_multiplier", max_length=80)
    multiplier: float = Field(default=1.0, gt=0, le=10)
    start_date: date | None = None
    end_date: date | None = None
    conditions: dict | None = None
    active: bool = True


class DynamicPricingRuleRead(DynamicPricingRuleCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    owner_id: int | None
    created_at: datetime


class CouponCreate(BaseModel):
    code: str = Field(min_length=3, max_length=64)
    discount_type: str = Field(default="percent", max_length=40)
    discount_value: int = Field(gt=0)
    starts_at: datetime | None = None
    ends_at: datetime | None = None
    max_redemptions: int | None = Field(default=None, ge=1)
    active: bool = True


class CouponRead(CouponCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    redemption_count: int
    created_at: datetime


class WalletRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    balance_cents: int
    reward_points: int
    currency: str
    updated_at: datetime


class WalletTransactionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    wallet_id: int
    kind: WalletTransactionKind
    amount_cents: int
    points: int
    reference_type: str | None
    reference_id: int | None
    memo: str | None
    created_at: datetime


class SupportTicketCreate(BaseModel):
    subject: str = Field(min_length=3, max_length=180)
    category: str = Field(default="general", max_length=80)
    priority: str = Field(default="normal", max_length=40)
    description: str = Field(min_length=5, max_length=5000)


class SupportTicketRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    assigned_to: int | None
    subject: str
    category: str
    priority: str
    status: TicketStatus
    description: str
    resolution: str | None
    created_at: datetime
    updated_at: datetime


class SupportTicketUpdate(BaseModel):
    assigned_to: int | None = None
    status: TicketStatus | None = None
    priority: str | None = Field(default=None, max_length=40)
    resolution: str | None = Field(default=None, max_length=3000)


class DisputeCreate(BaseModel):
    booking_id: int
    reason: str = Field(min_length=3, max_length=180)
    description: str | None = Field(default=None, max_length=5000)
    requested_amount_cents: int = Field(default=0, ge=0)


class DisputeRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    booking_id: int
    user_id: int
    status: DisputeStatus
    reason: str
    description: str | None
    requested_amount_cents: int
    resolution: str | None
    created_at: datetime
    resolved_at: datetime | None


class DisputeUpdate(BaseModel):
    status: DisputeStatus | None = None
    resolution: str | None = Field(default=None, max_length=3000)


class NotificationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    channel: NotificationChannel
    title: str
    body: str
    metadata_json: dict | None
    read_at: datetime | None
    created_at: datetime


class ConversationCreate(BaseModel):
    booking_id: int | None = None
    owner_id: int
    renter_id: int
    subject: str = Field(default="Rental conversation", max_length=180)


class ConversationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    booking_id: int | None
    owner_id: int
    renter_id: int
    subject: str
    created_at: datetime


class ChatMessageCreate(BaseModel):
    body: str = Field(min_length=1, max_length=4000)
    attachment_url: str | None = Field(default=None, max_length=500)


class ChatMessageRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    conversation_id: int
    sender_id: int
    body: str
    attachment_url: str | None
    read_at: datetime | None
    created_at: datetime


class FraudSignalCreate(BaseModel):
    user_id: int | None = None
    booking_id: int | None = None
    signal_type: str = Field(min_length=2, max_length=100)
    severity: FraudSeverity = FraudSeverity.low
    score: int = Field(default=0, ge=0, le=100)
    description: str | None = Field(default=None, max_length=3000)


class FraudSignalRead(FraudSignalCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    resolved: bool
    created_at: datetime


class AuditLogRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    actor_id: int | None
    action: str
    entity_type: str
    entity_id: str | None
    ip_address: str | None
    metadata_json: dict | None
    created_at: datetime


class CommissionRuleCreate(BaseModel):
    name: str = Field(min_length=2, max_length=160)
    percentage_bps: int = Field(default=1200, ge=0, le=10000)
    fixed_fee_cents: int = Field(default=0, ge=0)
    country: str | None = Field(default=None, max_length=120)
    category: str | None = Field(default=None, max_length=80)
    active: bool = True


class CommissionRuleRead(CommissionRuleCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int


class AiRecommendationRead(BaseModel):
    car: CarRead
    score: int
    reasons: list[str]


class AiPricingSuggestion(BaseModel):
    car_id: int
    base_daily_rate_cents: int
    suggested_daily_rate_cents: int
    demand_index: int
    confidence: int
    explanation: str


class OwnerAnalytics(BaseModel):
    vehicles: int
    bookings: int
    gross_revenue_cents: int
    occupancy_rate: float
    average_rating: float | None
    open_support_tickets: int


class AdminAnalytics(BaseModel):
    revenue_by_status: dict
    users_by_role: dict
    booking_statuses: dict
    vehicle_statuses: dict
    risk_distribution: dict
