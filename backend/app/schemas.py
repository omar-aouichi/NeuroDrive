import re
from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
MOROCCAN_PHONE_PATTERN = re.compile(r"^(?:\+212|0)(?:5|6|7)\d{8}$")


def normalize_email_value(value: str) -> str:
    email = value.strip().lower()
    if len(email) > 255 or not EMAIL_PATTERN.fullmatch(email):
        raise ValueError("Enter a valid email address")
    return email


from app.models import (
    AccidentReportStatus,
    AnnouncementTarget,
    BackupStatus,
    BookingRiskLabel,
    BookingStatus,
    CalendarSyncProvider,
    ChargeReviewStatus,
    CancellationActorType,
    CancellationPolicyType,
    CertificationStatus,
    DamageClaimStatus,
    DamagePhotoComparisonStatus,
    DocumentOcrStatus,
    DepositStatus,
    DepositTransactionKind,
    DisputeStatus,
    DocumentKind,
    DocumentStatus,
    FraudSeverity,
    FraudRuleAction,
    BlacklistSubjectType,
    BusinessRentalStatus,
    DemandSignalType,
    ExportReportFormat,
    ExportReportStatus,
    EducationAudience,
    ExtraDriverStatus,
    ExtraServiceType,
    FuelPolicyType,
    ImpersonationStatus,
    ImportJobStatus,
    KeyHandoverStatus,
    LongTermRentalStatus,
    MobilePlatform,
    NoShowStatus,
    ReasonCodeCategory,
    RenterTrustLevel,
    WebhookDeliveryStatus,
    InsuranceCoverageType,
    IdentityCheckStatus,
    KycStatus,
    LostItemStatus,
    MaintenanceStatus,
    ModerationQueueStatus,
    NotificationChannel,
    OwnerVerificationLevel,
    OwnerPayoutStatus,
    PaymentStatus,
    PolicyViolationStatus,
    PolicyViolationType,
    PrivacyRequestStatus,
    RentalContractStatus,
    SecurityEventSeverity,
    TicketStatus,
    TrafficFineType,
    TripInspectionStatus,
    TripExtensionStatus,
    TripInspectionType,
    UserAccountState,
    UserReportStatus,
    UserReportType,
    UserRole,
    VehicleImmobilizationStatus,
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

    @field_validator("phone")
    @classmethod
    def validate_moroccan_phone(cls, phone: str | None) -> str | None:
        if phone and not MOROCCAN_PHONE_PATTERN.fullmatch(phone.strip()):
            raise ValueError("Enter a valid Moroccan phone number")
        return phone.strip() if phone else phone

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

    @field_validator("phone")
    @classmethod
    def validate_moroccan_phone(cls, phone: str | None) -> str | None:
        if phone and not MOROCCAN_PHONE_PATTERN.fullmatch(phone.strip()):
            raise ValueError("Enter a valid Moroccan phone number")
        return phone.strip() if phone else phone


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
    currency: str = Field(default="MAD", min_length=3, max_length=3)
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
    insurance_product_id: int | None = None
    cancellation_policy_type: CancellationPolicyType = CancellationPolicyType.moderate
    pickup_location_type: str = Field(default="owner_location", max_length=80)
    delivery_address: str | None = Field(default=None, max_length=255)
    delivery_distance_km: float | None = Field(default=None, ge=0, le=500)
    scheduled_return_at: datetime | None = None
    mileage_limit_km_per_day: int = Field(default=300, ge=0)
    extra_mileage_rate_cents: int = Field(default=200, ge=0)
    unlimited_mileage: bool = False
    fuel_policy: FuelPolicyType = FuelPolicyType.same_to_same
    long_term_mode: bool = False
    weekly_discount_bps: int = Field(default=0, ge=0, le=10000)
    monthly_discount_bps: int = Field(default=0, ge=0, le=10000)
    business_account_id: int | None = None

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
    base_total_cents: int = 0
    insurance_total_cents: int = 0
    delivery_fee_cents: int = 0
    extra_fee_cents: int = 0
    deposit_cents: int = 0
    insurance_product_id: int | None = None
    cancellation_policy_type: CancellationPolicyType = CancellationPolicyType.moderate
    pickup_location_type: str = "owner_location"
    delivery_address: str | None = None
    delivery_distance_km: float | None = None
    scheduled_return_at: datetime | None = None
    no_show_fee_cents: int = 0
    late_return_fee_cents: int = 0
    mileage_limit_km_per_day: int = 300
    extra_mileage_rate_cents: int = 200
    unlimited_mileage: bool = False
    fuel_policy: FuelPolicyType = FuelPolicyType.same_to_same
    long_term_mode: bool = False
    weekly_discount_bps: int = 0
    monthly_discount_bps: int = 0
    business_account_id: int | None = None
    blocked_until_resolved: bool = False
    renter_risk_score: int = 20
    manual_review_required: bool = False
    status: BookingStatus
    created_at: datetime
    car: CarRead | None = None
    deposit_status: DepositStatus | None = None
    insurance_name: str | None = None
    contract_url: str | None = None
    pickup_status: TripInspectionStatus | None = None
    return_status: TripInspectionStatus | None = None


class PaymentCreate(BaseModel):
    booking_id: int
    payment_card_fingerprint: str | None = Field(default=None, max_length=255)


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
    vehicle_ratings_json: dict | None = None
    owner_ratings_json: dict | None = None
    renter_ratings_json: dict | None = None


class ReviewRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    booking_id: int
    car_id: int
    reviewer_id: int
    rating: int
    comment: str
    vehicle_ratings_json: dict | None = None
    owner_ratings_json: dict | None = None
    renter_ratings_json: dict | None = None
    moderation_status: str = "visible"
    suspicious_score: int = 0
    reported_count: int = 0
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
        if status not in {DocumentStatus.valid, DocumentStatus.approved, DocumentStatus.rejected, DocumentStatus.expired}:
            raise ValueError("Use valid, approved, rejected, or expired")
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

class CancellationPolicyRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    policy_type: CancellationPolicyType
    name: str
    free_cancellation_hours: int
    partial_refund_hours: int
    partial_refund_percent: int
    owner_penalty_cents: int
    renter_penalty_cents: int
    admin_override_allowed: bool
    active: bool


class InsuranceProductCreate(BaseModel):
    name: str = Field(min_length=2, max_length=160)
    coverage_type: InsuranceCoverageType = InsuranceCoverageType.basic
    daily_rate_cents: int = Field(ge=0)
    currency: str = Field(default="MAD", min_length=3, max_length=3)
    deductible_cents: int = Field(default=0, ge=0)
    coverage_limit_cents: int | None = Field(default=None, ge=0)
    terms_text: str | None = Field(default=None, max_length=4000)
    terms_url: str | None = Field(default=None, max_length=500)
    active: bool = True


class InsuranceProductRead(InsuranceProductCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int


class BookingInsuranceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    booking_id: int
    product_id: int | None
    coverage_type: InsuranceCoverageType
    name: str
    daily_rate_cents: int
    days: int
    total_cents: int
    currency: str
    terms_snapshot: str | None
    document_url: str | None
    selected_at: datetime


class DepositTransactionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    deposit_id: int
    kind: DepositTransactionKind
    amount_cents: int
    memo: str | None
    created_by: int | None
    created_at: datetime


class SecurityDepositRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    booking_id: int
    renter_id: int
    amount_cents: int
    currency: str
    status: DepositStatus
    charged_cents: int
    released_cents: int
    release_delay_hours: int
    authorized_at: datetime | None
    held_at: datetime | None
    release_scheduled_at: datetime | None
    released_at: datetime | None
    admin_approved_by: int | None
    admin_approved_at: datetime | None
    created_at: datetime


class DepositChargeDecision(BaseModel):
    amount_cents: int = Field(ge=0)
    kind: DepositTransactionKind = DepositTransactionKind.partial_charge
    memo: str | None = Field(default=None, max_length=255)

    @field_validator("kind")
    @classmethod
    def charge_kind_only(cls, kind: DepositTransactionKind) -> DepositTransactionKind:
        if kind not in {DepositTransactionKind.partial_charge, DepositTransactionKind.full_charge, DepositTransactionKind.release}:
            raise ValueError("Use partial_charge, full_charge, or release")
        return kind


class TripActionRead(BaseModel):
    booking: BookingRead
    message: str


class TripInspectionCreate(BaseModel):
    photo_urls: list[str] = Field(default_factory=list, max_length=16)
    fuel_level_percent: int = Field(ge=0, le=100)
    mileage: int = Field(ge=0)
    checklist: dict = Field(default_factory=dict)
    cleanliness_checklist: dict | None = None
    fuel_gauge_photo_urls: list[str] = Field(default_factory=list, max_length=8)
    cleanliness_score: int | None = Field(default=None, ge=0, le=100)
    condition_notes: str | None = Field(default=None, max_length=3000)
    renter_signature: str | None = Field(default=None, max_length=255)
    owner_signature: str | None = Field(default=None, max_length=255)
    damage_fee_cents: int = Field(default=0, ge=0)
    cleaning_fee_cents: int = Field(default=0, ge=0)
    late_return_hours: int = Field(default=0, ge=0)
    reported_problem: bool = False


class TripInspectionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    booking_id: int
    inspection_type: TripInspectionType
    performed_by: int
    status: TripInspectionStatus
    photo_urls: list | None
    fuel_level_percent: int
    mileage: int
    checklist: dict | None
    cleanliness_checklist: dict | None
    fuel_gauge_photo_urls: list | None
    cleanliness_score: int | None
    condition_notes: str | None
    renter_signature: str | None
    owner_signature: str | None
    comparison_summary: dict | None
    late_fee_cents: int
    damage_fee_cents: int
    cleaning_fee_cents: int
    fuel_fee_cents: int
    mileage_fee_cents: int
    total_extra_fee_cents: int
    admin_review_required: bool
    created_at: datetime
    submitted_at: datetime | None


class DamageClaimCreate(BaseModel):
    booking_id: int
    title: str = Field(min_length=3, max_length=180)
    description: str = Field(min_length=10, max_length=5000)
    proof_urls: list[str] = Field(default_factory=list, max_length=20)
    estimated_repair_cents: int = Field(default=0, ge=0)


class DamageClaimResponse(BaseModel):
    renter_response: str = Field(min_length=3, max_length=5000)


class DamageClaimDecision(BaseModel):
    status: DamageClaimStatus
    approved_charge_cents: int = Field(default=0, ge=0)
    admin_notes: str | None = Field(default=None, max_length=3000)

    @field_validator("status")
    @classmethod
    def status_must_be_review_result(cls, status: DamageClaimStatus) -> DamageClaimStatus:
        if status not in {DamageClaimStatus.under_review, DamageClaimStatus.accepted, DamageClaimStatus.rejected, DamageClaimStatus.paid}:
            raise ValueError("Use under_review, accepted, rejected, or paid")
        return status


class DamageClaimRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    booking_id: int
    car_id: int
    owner_id: int
    renter_id: int
    status: DamageClaimStatus
    title: str
    description: str
    proof_urls: list | None
    renter_response: str | None
    estimated_repair_cents: int
    approved_charge_cents: int
    deposit_deduction_cents: int
    admin_notes: str | None
    created_at: datetime
    updated_at: datetime
    resolved_at: datetime | None


class RentalContractRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    booking_id: int
    status: RentalContractStatus
    pdf_url: str
    content_json: dict | None
    renter_signature: str | None
    owner_signature: str | None
    generated_at: datetime
    signed_at: datetime | None


class ContractSignature(BaseModel):
    renter_signature: str | None = Field(default=None, max_length=255)
    owner_signature: str | None = Field(default=None, max_length=255)


class MaintenanceRecordCreate(BaseModel):
    car_id: int
    maintenance_type: str = Field(min_length=2, max_length=100)
    status: MaintenanceStatus = MaintenanceStatus.scheduled
    due_date: date | None = None
    mileage_due: int | None = Field(default=None, ge=0)
    cost_cents: int = Field(default=0, ge=0)
    makes_vehicle_unavailable: bool = False
    notes: str | None = Field(default=None, max_length=3000)


class MaintenanceRecordRead(MaintenanceRecordCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    completed_at: datetime | None
    created_at: datetime


class FavoriteCarRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    car_id: int
    created_at: datetime
    car: CarRead | None = None


class SavedSearchCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    filters_json: dict
    notify_similar: bool = True
    notify_price_drop: bool = True


class SavedSearchRead(SavedSearchCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    created_at: datetime


class RecentlyViewedCarRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    car_id: int
    viewed_at: datetime
    car: CarRead | None = None


class VehicleComparisonItem(BaseModel):
    car: CarRead
    insurance_options: list[InsuranceProductRead]
    deposit_cents: int
    mileage_limit_km_per_day: int
    delivery_available: bool
    cancellation_policy: CancellationPolicyType
    owner_rating: float | None


class OwnerVerificationProfileRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    owner_id: int
    level: OwnerVerificationLevel
    completed_bookings: int
    average_rating: float | None
    cancellation_rate: float
    response_time_minutes: int
    fraud_reports: int
    updated_at: datetime


class FleetCompanyCreate(BaseModel):
    company_name: str = Field(min_length=2, max_length=180)
    tax_identifier: str | None = Field(default=None, max_length=120)
    business_license_number: str | None = Field(default=None, max_length=120)
    branches_json: list | None = None
    pickup_offices_json: list | None = None


class FleetCompanyRead(FleetCompanyCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    owner_id: int
    created_at: datetime


class OwnerAdvancedAnalytics(BaseModel):
    monthly_earnings: list[dict]
    top_vehicles: list[dict]
    occupancy_by_vehicle: list[dict]
    cancelled_booking_stats: dict
    average_rating_by_vehicle: list[dict]
    revenue_by_city: dict
    revenue_by_category: dict
    maintenance_cost_cents: int
    net_profit_estimate_cents: int
    upcoming_bookings: list[BookingRead]
    document_renewal_alerts: list[dict]
    low_performance_vehicles: list[dict]


class ModerationQueueItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    queue_type: str
    entity_type: str
    entity_id: str | None
    priority: str
    status: ModerationQueueStatus
    summary: str
    metadata_json: dict | None
    assigned_to: int | None
    created_at: datetime
    resolved_at: datetime | None


class AdminFinancialControl(BaseModel):
    commission_rules: list[CommissionRuleRead]
    pending_payouts_cents: int
    paid_payouts_cents: int
    failed_payouts: int
    refund_logs: list[dict]
    deposit_logs: list[DepositTransactionRead]
    monthly_revenue: list[dict]
    revenue_by_city: dict
    revenue_by_vehicle_category: dict
    tax_report: dict


class SecurityEventRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int | None
    ip_address: str | None
    event_type: str
    severity: SecurityEventSeverity
    device_fingerprint: str | None
    metadata_json: dict | None
    resolved: bool
    created_at: datetime


class GeoMarketRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    country: str
    city: str
    airport_name: str | None
    train_station_name: str | None
    zones_json: list | None
    languages_json: list | None
    currency: str
    active: bool


class LocalizationBundle(BaseModel):
    default_currency: str = "MAD"
    supported_languages: list[str]
    rtl_languages: list[str]
    cities: list[GeoMarketRead]
    airports: list[dict]
    invoice_profile: dict

class ActionReason(BaseModel):
    reason_code: str = Field(min_length=2, max_length=80)
    reason_note: str | None = Field(default=None, max_length=2000)


class ImpersonationStart(BaseModel):
    target_user_id: int
    reason: str = Field(min_length=8, max_length=3000)


class ImpersonationSessionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    admin_id: int
    target_user_id: int
    reason: str
    read_only: bool
    status: ImpersonationStatus
    started_at: datetime
    ended_at: datetime | None
    last_action_at: datetime | None
    access_token: str | None = None


class BlacklistEntryCreate(BaseModel):
    subject_type: BlacklistSubjectType
    value: str = Field(min_length=2, max_length=255)
    reason: str = Field(min_length=4, max_length=3000)
    expires_at: datetime | None = None


class BlacklistEntryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    subject_type: BlacklistSubjectType
    value: str
    normalized_value: str
    reason: str
    active: bool
    created_by: int
    created_at: datetime
    expires_at: datetime | None


class NoShowCreate(BaseModel):
    fee_cents: int = Field(default=0, ge=0)
    reason: str | None = Field(default=None, max_length=2000)
    admin_review_required: bool = True


class NoShowRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    booking_id: int
    renter_id: int
    owner_id: int
    fee_cents: int
    status: NoShowStatus
    admin_review_required: bool
    marked_by: int
    reason: str | None
    created_at: datetime
    resolved_at: datetime | None


class LateReturnAutomationRead(BaseModel):
    booking: BookingRead
    reminder_sent: bool
    warning_sent: bool
    admin_notified: bool
    calculated_fee_cents: int
    hours_late: int


class ExtraServiceCreate(BaseModel):
    car_id: int | None = None
    name: str = Field(min_length=2, max_length=160)
    service_type: ExtraServiceType
    price_cents: int = Field(ge=0)
    currency: str = Field(default="MAD", min_length=3, max_length=3)
    available: bool = True
    quantity: int = Field(default=1, ge=0)
    rules: str | None = Field(default=None, max_length=3000)


class ExtraServiceRead(ExtraServiceCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    owner_id: int
    created_at: datetime


class BookingExtraCreate(BaseModel):
    extra_service_id: int
    quantity: int = Field(default=1, ge=1)


class BookingExtraRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    booking_id: int
    extra_service_id: int
    quantity: int
    total_cents: int
    created_at: datetime


class ExtraDriverCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=160)
    license_document_url: str | None = Field(default=None, max_length=500)
    fee_cents: int = Field(default=0, ge=0)


class ExtraDriverDecision(BaseModel):
    status: ExtraDriverStatus
    owner_approved: bool = False
    insurance_validated: bool = False
    reason_note: str | None = Field(default=None, max_length=2000)


class ExtraDriverRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    booking_id: int
    renter_id: int
    full_name: str
    license_document_url: str | None
    kyc_status: KycStatus
    fee_cents: int
    owner_approved: bool
    insurance_validated: bool
    status: ExtraDriverStatus
    created_at: datetime


class BusinessRentalAccountCreate(BaseModel):
    company_name: str = Field(min_length=2, max_length=180)
    tax_identifier: str | None = Field(default=None, max_length=120)
    billing_email: str = Field(max_length=255)
    monthly_invoice: bool = True
    corporate_discount_bps: int = Field(default=0, ge=0, le=10000)


class BusinessRentalAccountRead(BusinessRentalAccountCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    status: BusinessRentalStatus
    approved_by: int | None
    approved_at: datetime | None
    created_at: datetime


class LongTermRentalRequestCreate(BaseModel):
    booking_id: int | None = None
    car_id: int
    weekly_discount_bps: int = Field(default=800, ge=0, le=10000)
    monthly_discount_bps: int = Field(default=1800, ge=0, le=10000)
    long_term_deposit_cents: int = Field(default=0, ge=0)
    maintenance_check_interval_days: int = Field(default=30, ge=7, le=120)


class LongTermRentalRequestRead(LongTermRentalRequestCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    renter_id: int
    renewal_requested: bool
    status: LongTermRentalStatus
    created_at: datetime


class SeasonalDemandSignalCreate(BaseModel):
    city: str = Field(min_length=2, max_length=120)
    start_date: date
    end_date: date
    signal_type: DemandSignalType
    demand_index: int = Field(default=50, ge=0, le=100)
    price_multiplier: float = Field(default=1.0, gt=0, le=5)
    reason: str | None = Field(default=None, max_length=2000)


class SeasonalDemandSignalRead(SeasonalDemandSignalCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime


class PricingRecommendationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    car_id: int
    owner_id: int
    recommendation_type: str
    message: str
    suggested_delta_percent: int
    confidence: int
    metadata_json: dict | None
    active: bool
    created_at: datetime


class AvailabilityConflictRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    car_id: int
    booking_id: int | None
    conflict_type: str
    severity: str
    description: str
    resolved: bool
    created_at: datetime


class BookingTimelineEventRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    booking_id: int
    event_type: str
    title: str
    actor_id: int | None
    metadata_json: dict | None
    created_at: datetime


class OwnerQualityMetricRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    owner_id: int
    average_response_time_minutes: int
    booking_approval_time_minutes: int
    cancellation_rate: float
    acceptance_rate: float
    completed_trips: int
    dispute_rate: float
    updated_at: datetime


class RenterTrustBadgeRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    renter_id: int
    level: RenterTrustLevel
    completed_bookings: int
    damage_claims: int
    late_returns: int
    payment_issues: int
    document_verified: bool
    updated_at: datetime


class SearchAlertCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    filters_json: dict
    email_enabled: bool = True
    push_enabled: bool = True
    price_drop_alert: bool = True
    availability_alert: bool = True


class SearchAlertRead(SearchAlertCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    created_at: datetime


class OwnerPublicProfileRead(BaseModel):
    owner: UserRead
    cars: list[CarRead]
    rating: float | None
    completed_rentals: int
    response_time_minutes: int
    verification_badge: str
    cancellation_rate: float
    joined_date: datetime
    reviews: list[ReviewRead]


class ReasonCodeCreate(BaseModel):
    code: str = Field(min_length=2, max_length=80)
    category: ReasonCodeCategory
    label: str = Field(min_length=2, max_length=180)
    required: bool = True
    active: bool = True


class ReasonCodeRead(ReasonCodeCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int


class ExportReportCreate(BaseModel):
    report_type: str = Field(min_length=2, max_length=80)
    format: ExportReportFormat = ExportReportFormat.csv
    params_json: dict | None = None


class ExportReportRead(ExportReportCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    status: ExportReportStatus
    requested_by: int
    file_url: str | None
    created_at: datetime
    completed_at: datetime | None


class WebhookEndpointCreate(BaseModel):
    url: str = Field(min_length=8, max_length=500)
    secret: str | None = Field(default=None, max_length=255)
    events: list[str] = Field(default_factory=list)
    active: bool = True


class WebhookEndpointRead(WebhookEndpointCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_by: int
    created_at: datetime


class WebhookDeliveryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    endpoint_id: int
    event_type: str
    payload_json: dict
    status: WebhookDeliveryStatus
    attempts: int
    response_code: int | None
    created_at: datetime
    delivered_at: datetime | None


class MobileDeviceCreate(BaseModel):
    platform: MobilePlatform = MobilePlatform.web
    device_token: str = Field(min_length=8, max_length=500)
    device_name: str | None = Field(default=None, max_length=160)
    app_version: str | None = Field(default=None, max_length=40)
    push_enabled: bool = True


class MobileDeviceRead(MobileDeviceCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    last_seen_at: datetime
    created_at: datetime


class MobileSessionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    device_id: int | None
    api_version: str
    app_version: str | None
    active: bool
    created_at: datetime
    last_seen_at: datetime


class ActivityHeatmap(BaseModel):
    searched_cities: dict
    booked_cities: dict
    high_cancellation_cities: dict
    high_fraud_risk_cities: dict
    low_supply_cities: dict
    high_demand_cities: dict


class CarRankingExplanation(BaseModel):
    car: CarRead
    score: int
    factors: dict

class BookingHandoverQrCreate(BaseModel):
    expires_at: datetime | None = None


class BookingHandoverQrRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    booking_id: int
    token: str
    qr_payload: dict
    status: HandoverQrStatus
    generated_by: int
    scanned_by: int | None
    contract_id: int | None
    inspection_id: int | None
    expires_at: datetime | None
    scanned_at: datetime | None
    created_at: datetime


class HandoverQrScan(BaseModel):
    token: str = Field(min_length=8, max_length=120)


class RentalContractVersionCreate(BaseModel):
    content_json: dict | None = None
    ip_address: str | None = Field(default=None, max_length=80)


class RentalContractVersionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    contract_id: int
    booking_id: int
    version_number: int
    status: ContractVersionStatus
    pdf_url: str
    content_json: dict
    owner_signature: str | None
    renter_signature: str | None
    signed_by_owner_at: datetime | None
    signed_by_renter_at: datetime | None
    ip_address: str | None
    created_by: int | None
    created_at: datetime


class VehicleIdentityCheckCreate(BaseModel):
    vin: str | None = Field(default=None, max_length=64)
    license_plate: str | None = Field(default=None, max_length=80)


class VehicleIdentityCheckRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    car_id: int
    vin: str | None
    license_plate: str | None
    duplicate_vin_count: int
    duplicate_plate_count: int
    suspicious: bool
    status: IdentityCheckStatus
    admin_warning: str | None
    created_at: datetime


class VehiclePlateHistoryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    car_id: int
    old_license_plate: str | None
    new_license_plate: str
    changed_by: int
    reason: str | None
    created_at: datetime


class CancellationRecordCreate(BaseModel):
    reason: str = Field(min_length=3, max_length=2000)
    actor_type: CancellationActorType


class CancellationRecordRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    booking_id: int
    actor_id: int
    actor_type: CancellationActorType
    reason: str
    refund_cents: int
    penalty_cents: int
    compensation_coupon_code: str | None
    owner_ranking_delta: int
    renter_risk_delta: int
    created_at: datetime


class TripExtensionRequestCreate(BaseModel):
    requested_end_date: date


class TripExtensionDecision(BaseModel):
    status: TripExtensionStatus
    decision_reason: str | None = Field(default=None, max_length=2000)


class TripExtensionRequestRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    booking_id: int
    requested_by: int
    requested_end_date: date
    status: TripExtensionStatus
    extra_days: int
    extra_price_cents: int
    extra_payment_required: bool
    contract_version_id: int | None
    owner_decision_by: int | None
    decision_reason: str | None
    created_at: datetime
    decided_at: datetime | None


class EmergencyCaseCreate(BaseModel):
    emergency_type: EmergencyType
    latitude: float | None = None
    longitude: float | None = None
    notes: str | None = Field(default=None, max_length=2000)


class EmergencyCaseRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    booking_id: int
    renter_id: int
    emergency_type: EmergencyType
    status: EmergencyStatus
    latitude: float | None
    longitude: float | None
    instructions: str
    support_ticket_id: int | None
    metadata_json: dict | None
    created_at: datetime
    resolved_at: datetime | None


class LostItemReportCreate(BaseModel):
    item_name: str = Field(min_length=2, max_length=160)
    description: str | None = Field(default=None, max_length=2000)
    delivery_fee_cents: int = Field(default=0, ge=0)
    status: LostItemStatus = LostItemStatus.reported


class LostItemReportRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    booking_id: int
    reported_by: int
    owner_id: int
    renter_id: int
    item_name: str
    description: str | None
    status: LostItemStatus
    delivery_fee_cents: int
    matched_report_id: int | None
    created_at: datetime
    closed_at: datetime | None


class VehicleReplacementOfferCreate(BaseModel):
    replacement_car_id: int
    admin_forced: bool = False


class VehicleReplacementDecision(BaseModel):
    status: ReplacementOfferStatus


class VehicleReplacementOfferRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    booking_id: int
    original_car_id: int
    replacement_car_id: int
    proposed_by: int
    status: ReplacementOfferStatus
    price_difference_cents: int
    refund_cents: int
    admin_forced: bool
    renter_decision_by: int | None
    created_at: datetime
    decided_at: datetime | None


class SimilarCarsResponse(BaseModel):
    unavailable_car_id: int
    alternatives: list[CarRead]


class ReviewReportCreate(BaseModel):
    reason: str = Field(min_length=3, max_length=180)


class ReviewReportRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    review_id: int
    reported_by: int
    reason: str
    status: ModerationQueueStatus
    created_at: datetime


class PriceTransparencySnapshotRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    booking_id: int
    daily_rate_cents: int
    days: int
    insurance_cents: int
    delivery_fee_cents: int
    extra_driver_fee_cents: int
    service_fee_cents: int
    tax_cents: int
    discount_cents: int
    deposit_cents: int
    total_pay_now_cents: int
    deposit_held_separately: bool
    created_at: datetime


class AvailabilityBlockRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    car_id: int
    start_date: date
    end_date: date
    reason: str
    created_by: int
    created_at: datetime


class VehicleCalendarSyncCreate(BaseModel):
    provider: CalendarSyncProvider = CalendarSyncProvider.ical
    external_calendar_url: str | None = Field(default=None, max_length=500)


class VehicleCalendarSyncRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    car_id: int
    owner_id: int
    provider: CalendarSyncProvider
    export_url: str | None
    external_calendar_url: str | None
    last_synced_at: datetime | None
    active: bool
    created_at: datetime


class OwnerChecklistItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    car_id: int
    owner_id: int
    key: str
    label: str
    completed: bool
    completed_at: datetime | None


class VehicleQualityScoreRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    car_id: int
    score: int
    photo_score: int
    description_score: int
    document_score: int
    owner_score: int
    price_score: int
    cancellation_score: int
    completed_trip_score: int
    updated_at: datetime


class VehicleEligibilityRuleCreate(BaseModel):
    car_id: int | None = None
    category: str | None = Field(default=None, max_length=80)
    min_account_age_days: int = Field(default=0, ge=0)
    min_driver_age: int = Field(default=18, ge=18)
    min_completed_bookings: int = Field(default=0, ge=0)
    min_trust_score: int = Field(default=0, ge=0, le=100)
    required_license_type: str | None = Field(default=None, max_length=80)
    higher_deposit_bps: int = Field(default=0, ge=0, le=10000)
    active: bool = True


class VehicleEligibilityRuleRead(VehicleEligibilityRuleCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime


class DynamicDepositQuote(BaseModel):
    car_id: int
    renter_id: int
    amount_cents: int
    factors: dict


class OwnerPayoutRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    booking_id: int
    owner_id: int
    amount_cents: int
    currency: str
    status: OwnerPayoutStatus
    hold_reason: str | None
    admin_approved_by: int | None
    scheduled_at: datetime | None
    paid_at: datetime | None
    created_at: datetime


class PlatformHealthSnapshotRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    api_status: str
    database_status: str
    payment_provider_status: str
    queue_worker_status: str
    email_sms_status: str
    failed_jobs: int
    slow_endpoints: list | None
    error_rate_percent: float
    metadata_json: dict | None
    created_at: datetime


class FeatureFlagCreate(BaseModel):
    key: str = Field(min_length=2, max_length=120)
    label: str = Field(min_length=2, max_length=180)
    status: FeatureFlagStatus = FeatureFlagStatus.enabled
    rules_json: dict | None = None


class FeatureFlagRead(FeatureFlagCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    updated_by: int | None
    updated_at: datetime


class TermsAcceptanceCreate(BaseModel):
    terms_version: str = Field(min_length=1, max_length=80)


class TermsAcceptanceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    terms_version: str
    ip_address: str | None
    user_agent: str | None
    accepted_at: datetime
    requires_reacceptance: bool


class PrivacyRequestCreate(BaseModel):
    request_type: str = Field(min_length=2, max_length=80)
    notes: str | None = Field(default=None, max_length=2000)


class PrivacyRequestRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    request_type: str
    status: PrivacyRequestStatus
    export_url: str | None
    notes: str | None
    created_at: datetime
    completed_at: datetime | None


class NotificationPreferenceUpdate(BaseModel):
    email_enabled: bool = True
    sms_enabled: bool = True
    push_enabled: bool = True
    marketing_enabled: bool = False
    document_visibility: str = Field(default="private", max_length=40)


class NotificationPreferenceRead(NotificationPreferenceUpdate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    updated_at: datetime


class AdminSimulationCreate(BaseModel):
    scenario_name: str = Field(min_length=2, max_length=180)
    inputs_json: dict


class AdminSimulationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_by: int
    scenario_name: str
    inputs_json: dict
    results_json: dict
    created_at: datetime


class SeoLandingPageCreate(BaseModel):
    slug: str = Field(min_length=2, max_length=160)
    title: str = Field(min_length=2, max_length=180)
    city: str | None = Field(default=None, max_length=120)
    category: str | None = Field(default=None, max_length=120)
    airport_name: str | None = Field(default=None, max_length=180)
    meta_description: str | None = Field(default=None, max_length=255)
    hero_copy: str = Field(min_length=10, max_length=3000)
    active: bool = True


class SeoLandingPageRead(SeoLandingPageCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime


class DamagePhotoComparisonCreate(BaseModel):
    before_photo_urls: list[str] | None = None
    after_photo_urls: list[str] | None = None
    ai_findings_json: dict | None = None


class DamagePhotoComparisonDecision(BaseModel):
    status: DamagePhotoComparisonStatus
    owner_confirmed: bool | None = None
    renter_disputed: bool | None = None
    admin_review_notes: str | None = Field(default=None, max_length=2000)


class DamagePhotoComparisonRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    booking_id: int
    pickup_inspection_id: int | None
    return_inspection_id: int | None
    before_photo_urls: list | None
    after_photo_urls: list | None
    ai_findings_json: dict | None
    new_scratches_count: int
    new_dents_count: int
    new_damage_detected: bool
    owner_confirmed: bool
    renter_disputed: bool
    admin_review_notes: str | None
    status: DamagePhotoComparisonStatus
    created_at: datetime
    reviewed_at: datetime | None


class DocumentOcrVerificationCreate(BaseModel):
    extracted_name: str | None = Field(default=None, max_length=180)
    extracted_license_number: str | None = Field(default=None, max_length=120)
    extracted_expiration_date: date | None = None
    blurry_document: bool = False
    fake_document_suspected: bool = False
    reused_document_suspected: bool = False
    confidence_score: float = Field(default=0, ge=0, le=100)
    autofill_profile_json: dict | None = None
    raw_ocr_json: dict | None = None


class DocumentOcrVerificationRead(DocumentOcrVerificationCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    document_id: int
    status: DocumentOcrStatus
    reviewed_by: int | None
    created_at: datetime
    reviewed_at: datetime | None


class KeyHandoverUpdate(BaseModel):
    owner_confirmed: bool = False
    renter_confirmed: bool = False
    returned_confirmed: bool = False
    lost_key_reported: bool = False
    lost_key_fee_cents: int = Field(default=0, ge=0)
    spare_key_status: str | None = Field(default=None, max_length=80)
    admin_dispute_required: bool = False
    notes: str | None = Field(default=None, max_length=2000)


class KeyHandoverRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    booking_id: int
    owner_confirmed_by: int | None
    owner_confirmed_at: datetime | None
    renter_confirmed_by: int | None
    renter_confirmed_at: datetime | None
    returned_confirmed_by: int | None
    returned_confirmed_at: datetime | None
    lost_key_reported: bool
    lost_key_fee_cents: int
    spare_key_status: str | None
    admin_dispute_required: bool
    status: KeyHandoverStatus
    notes: str | None
    created_at: datetime
    updated_at: datetime


class VehicleCleanlinessScoreCreate(BaseModel):
    inspection_id: int | None = None
    interior_score: int = Field(default=5, ge=1, le=5)
    exterior_score: int = Field(default=5, ge=1, le=5)
    smell_or_smoke_report: str | None = Field(default=None, max_length=1000)
    trash_left: bool = False
    photo_urls: list[str] | None = None
    cleaning_fee_requested_cents: int = Field(default=0, ge=0)
    owner_photo_proof_urls: list[str] | None = None


class VehicleCleanlinessScoreRead(VehicleCleanlinessScoreCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    booking_id: int
    admin_approved: bool
    status: PolicyViolationStatus
    created_at: datetime


class VehicleUsagePolicyUpsert(BaseModel):
    smoking_allowed: bool = False
    pets_allowed: bool = False
    cleaning_penalty_cents: int = Field(default=50000, ge=0)
    violation_fee_cents: int = Field(default=75000, ge=0)
    notes: str | None = Field(default=None, max_length=2000)


class VehicleUsagePolicyRead(VehicleUsagePolicyUpsert):
    model_config = ConfigDict(from_attributes=True)

    id: int
    car_id: int
    updated_by: int | None
    created_at: datetime
    updated_at: datetime


class PolicyViolationCreate(BaseModel):
    violation_type: PolicyViolationType
    evidence_urls: list[str] | None = None
    requested_fee_cents: int = Field(default=0, ge=0)
    renter_response: str | None = Field(default=None, max_length=2000)


class PolicyViolationDecision(BaseModel):
    status: PolicyViolationStatus
    admin_decision: str | None = Field(default=None, max_length=2000)
    approved_fee_cents: int = Field(default=0, ge=0)


class PolicyViolationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    booking_id: int
    car_id: int
    reporter_id: int
    violation_type: PolicyViolationType
    evidence_urls: list | None
    requested_fee_cents: int
    renter_response: str | None
    admin_decision: str | None
    status: PolicyViolationStatus
    created_at: datetime
    resolved_at: datetime | None


class TrafficFineReportCreate(BaseModel):
    fine_type: TrafficFineType
    fine_date: datetime
    amount_cents: int = Field(ge=0)
    proof_urls: list[str] | None = None


class TrafficFineDecision(BaseModel):
    status: ChargeReviewStatus
    renter_charged: bool = False
    renter_disputed: bool = False
    payment_status: PaymentStatus = PaymentStatus.pending


class TrafficFineReportRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    booking_id: int
    fine_type: TrafficFineType
    fine_date: datetime
    amount_cents: int
    proof_urls: list | None
    renter_charged: bool
    renter_disputed: bool
    payment_status: PaymentStatus
    status: ChargeReviewStatus
    admin_verified_by: int | None
    admin_verified_at: datetime | None
    created_at: datetime


class TollFeeReportCreate(BaseModel):
    amount_cents: int = Field(ge=0)
    route_label: str | None = Field(default=None, max_length=180)
    proof_urls: list[str] | None = None
    admin_review_required: bool = False


class TollFeeDecision(BaseModel):
    status: ChargeReviewStatus
    disputed: bool = False
    payment_status: PaymentStatus = PaymentStatus.pending


class TollFeeReportRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    booking_id: int
    amount_cents: int
    route_label: str | None
    proof_urls: list | None
    disputed: bool
    admin_review_required: bool
    payment_status: PaymentStatus
    status: ChargeReviewStatus
    created_at: datetime
    resolved_at: datetime | None


class AccidentReportCreate(BaseModel):
    description: str = Field(min_length=5, max_length=4000)
    photo_urls: list[str] | None = None
    police_report_url: str | None = Field(default=None, max_length=500)
    insurance_report_url: str | None = Field(default=None, max_length=500)
    emergency_contact: str | None = Field(default=None, max_length=180)


class AccidentReportRead(AccidentReportCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    booking_id: int
    reporter_id: int
    insurance_claim_id: str | None
    vehicle_marked_unavailable: bool
    status: AccidentReportStatus
    created_at: datetime
    resolved_at: datetime | None


class VehicleImmobilizationCreate(BaseModel):
    status: VehicleImmobilizationStatus
    reason: str = Field(min_length=3, max_length=2000)


class VehicleImmobilizationRead(VehicleImmobilizationCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    car_id: int
    active: bool
    started_by: int | None
    resolved_by: int | None
    started_at: datetime
    resolved_at: datetime | None


class SmartFraudRuleCreate(BaseModel):
    name: str = Field(min_length=2, max_length=180)
    conditions_json: dict
    action: FraudRuleAction
    active: bool = True


class SmartFraudRuleRead(SmartFraudRuleCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_by: int | None
    created_at: datetime


class FraudRuleEvaluationRequest(BaseModel):
    context_json: dict


class FraudRuleEvaluationResult(BaseModel):
    matched_rules: list[SmartFraudRuleRead]
    actions: list[str]
    manual_review_required: bool


class InternalAdminNoteCreate(BaseModel):
    entity_type: str = Field(min_length=2, max_length=80)
    entity_id: str = Field(min_length=1, max_length=80)
    note: str = Field(min_length=2, max_length=4000)
    private: bool = True


class InternalAdminNoteRead(InternalAdminNoteCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_by: int
    created_at: datetime


class UserReportCreate(BaseModel):
    reported_user_id: int | None = None
    booking_id: int | None = None
    report_type: UserReportType
    description: str = Field(min_length=5, max_length=4000)
    evidence_urls: list[str] | None = None


class UserReportUpdate(BaseModel):
    status: UserReportStatus
    admin_notes: str | None = Field(default=None, max_length=2000)


class UserReportRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    reporter_id: int
    reported_user_id: int | None
    booking_id: int | None
    report_type: UserReportType
    description: str
    evidence_urls: list | None
    status: UserReportStatus
    admin_notes: str | None
    created_at: datetime
    resolved_at: datetime | None


class VehicleSafetyChecklistUpsert(BaseModel):
    brakes: bool = False
    lights: bool = False
    tires: bool = False
    seat_belts: bool = False
    air_conditioning: bool = False
    engine_warning_lights: bool = False
    spare_tire: bool = False
    documents: bool = False
    insurance: bool = False
    notes: str | None = Field(default=None, max_length=2000)


class VehicleSafetyChecklistRead(VehicleSafetyChecklistUpsert):
    model_config = ConfigDict(from_attributes=True)

    id: int
    car_id: int
    completed_by: int | None
    completed_at: datetime | None


class BookingRiskAssessmentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    booking_id: int
    risk_label: BookingRiskLabel
    score: int
    factors_json: dict | None
    manual_review_required: bool
    created_at: datetime
    updated_at: datetime


class EducationArticleCreate(BaseModel):
    audience: EducationAudience
    slug: str = Field(min_length=2, max_length=160)
    title: str = Field(min_length=2, max_length=180)
    section: str = Field(min_length=2, max_length=120)
    body: str = Field(min_length=10, max_length=6000)
    active: bool = True


class EducationArticleRead(EducationArticleCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime


class AdminAnnouncementCreate(BaseModel):
    title: str = Field(min_length=2, max_length=180)
    body: str = Field(min_length=5, max_length=4000)
    target: AnnouncementTarget = AnnouncementTarget.all_users
    city: str | None = Field(default=None, max_length=120)
    active: bool = True


class AdminAnnouncementRead(AdminAnnouncementCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_by: int | None
    created_at: datetime
    sent_at: datetime | None


class CommissionExperimentCreate(BaseModel):
    name: str = Field(min_length=2, max_length=180)
    city: str | None = Field(default=None, max_length=120)
    vehicle_category: str | None = Field(default=None, max_length=120)
    owner_segment: str | None = Field(default=None, max_length=120)
    commission_bps: int = Field(ge=0, le=10000)
    active: bool = True
    starts_at: datetime | None = None
    ends_at: datetime | None = None


class CommissionExperimentRead(CommissionExperimentCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_by: int | None
    created_at: datetime


class VehicleImportJobCreate(BaseModel):
    import_type: str = Field(default="csv", max_length=80)
    source_file_url: str | None = Field(default=None, max_length=500)
    total_rows: int = Field(default=0, ge=0)


class VehicleImportJobRead(VehicleImportJobCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    owner_id: int
    processed_rows: int
    failed_rows: int
    status: ImportJobStatus
    result_json: dict | None
    created_at: datetime
    completed_at: datetime | None


class DatabaseBackupRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_by: int | None
    status: BackupStatus
    backup_url: str | None
    size_bytes: int
    health_status: str
    scheduled: bool
    created_at: datetime
    completed_at: datetime | None
    restored_at: datetime | None
