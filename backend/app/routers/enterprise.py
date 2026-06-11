from datetime import date, datetime, timedelta
import secrets

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import create_access_token
from app.deps import get_current_user, require_role
from app.models import (
    AccidentReport,
    AccidentReportStatus,
    AdminAnnouncement,
    AdminImpersonationSession,
    AnnouncementTarget,
    AvailabilityBlock,
    AvailabilityConflict,
    BlacklistEntry,
    BlacklistSubjectType,
    BookingExtra,
    BookingTimelineEvent,
    BusinessRentalAccount,
    BusinessRentalEmployee,
    BusinessRentalStatus,
    ExtraDriver,
    ExtraDriverStatus,
    ExtraService,
    LongTermRentalRequest,
    MobileDevice,
    MobileSession,
    NoShowRecord,
    NoShowStatus,
    OwnerPublicProfile,
    OwnerQualityMetric,
    PricingRecommendation,
    ReasonCode,
    RenterTrustBadge,
    RenterTrustLevel,
    SearchAlert,
    SeasonalDemandSignal,
    WebhookDelivery,
    WebhookEndpoint,
    WebhookDeliveryStatus,
    ExportReport,
    ExportReportStatus,
    AdminSimulation,
    BackupStatus,
    BookingHandoverQr,
    BookingRiskAssessment,
    BookingRiskLabel,
    CalendarSyncProvider,
    CancellationActorType,
    ChargeReviewStatus,
    CancellationRecord,
    CommissionExperiment,
    ContractVersionStatus,
    DamagePhotoComparison,
    DamagePhotoComparisonStatus,
    DatabaseBackup,
    DocumentOcrStatus,
    DocumentOcrVerification,
    EducationArticle,
    EducationAudience,
    EmergencyCase,
    EmergencyStatus,
    FeatureFlag,
    FeatureFlagStatus,
    FraudRuleAction,
    HandoverQrStatus,
    IdentityCheckStatus,
    ImportJobStatus,
    InternalAdminNote,
    KeyHandoverRecord,
    KeyHandoverStatus,
    LostItemReport,
    NotificationPreference,
    OwnerChecklistItem,
    OwnerPayout,
    OwnerPayoutStatus,
    PlatformHealthSnapshot,
    PolicyViolationReport,
    PolicyViolationStatus,
    PriceTransparencySnapshot,
    PrivacyRequest,
    PrivacyRequestStatus,
    RentalContractVersion,
    ReplacementOfferStatus,
    SmartFraudRule,
    ReviewReport,
    SeoLandingPage,
    TermsAcceptance,
    TollFeeReport,
    TrafficFineReport,
    TripExtensionRequest,
    TripExtensionStatus,
    VehicleCalendarSync,
    UserReport,
    UserReportStatus,
    VehicleCleanlinessScore,
    VehicleEligibilityRule,
    VehicleIdentityCheck,
    VehicleImmobilizationRecord,
    VehicleImmobilizationStatus,
    VehicleImportJob,
    VehiclePlateHistory,
    VehicleQualityScore,
    VehicleReplacementOffer,
    VehicleSafetyChecklist,
    VehicleUsagePolicy,
    AuditLog,
    Booking,
    BookingStatus,
    BookingInsurance,
    CancellationPolicy,
    CancellationPolicyType,
    DamageClaim,
    DamageClaimStatus,
    DepositStatus,
    DepositTransaction,
    DepositTransactionKind,
    FavoriteCar,
    FleetCompany,
    GeoMarket,
    InsuranceProduct,
    ImpersonationStatus,
    MaintenanceStatus,
    ModerationQueueItem,
    NotificationChannel,
    OwnerVerificationLevel,
    OwnerVerificationProfile,
    RecentlyViewedCar,
    RentalContract,
    RentalContractStatus,
    SavedSearch,
    SecurityDeposit,
    SecurityEvent,
    TripInspection,
    TripInspectionStatus,
    TripInspectionType,
    VehicleMaintenanceRecord,
    Car,
    ChatMessage,
    CommissionRule,
    Conversation,
    Coupon,
    Dispute,
    DisputeStatus,
    DocumentKind,
    DocumentStatus,
    DynamicPricingRule,
    FraudSeverity,
    FraudSignal,
    KycCase,
    KycStatus,
    Notification,
    Payment,
    PaymentStatus,
    Review,
    SupportTicket,
    TicketStatus,
    User,
    UserAccountState,
    UserRole,
    UserTrustProfile,
    VehicleOperationalProfile,
    VehicleStatus,
    VerificationDocument,
    Wallet,
    WalletTransaction,
)
from app.schemas import (
    AccidentReportCreate,
    AccidentReportRead,
    ActionReason,
    AdminAnnouncementCreate,
    AdminAnnouncementRead,
    AdminSimulationCreate,
    AdminSimulationRead,
    BookingHandoverQrCreate,
    BookingRiskAssessmentRead,
    BookingHandoverQrRead,
    CancellationRecordCreate,
    CancellationRecordRead,
    CommissionExperimentCreate,
    CommissionExperimentRead,
    DamagePhotoComparisonCreate,
    DamagePhotoComparisonDecision,
    DamagePhotoComparisonRead,
    DatabaseBackupRead,
    DocumentOcrVerificationCreate,
    DocumentOcrVerificationRead,
    DynamicDepositQuote,
    EducationArticleCreate,
    EducationArticleRead,
    EmergencyCaseCreate,
    EmergencyCaseRead,
    FeatureFlagCreate,
    FeatureFlagRead,
    FraudRuleEvaluationRequest,
    FraudRuleEvaluationResult,
    HandoverQrScan,
    InternalAdminNoteCreate,
    InternalAdminNoteRead,
    KeyHandoverRead,
    KeyHandoverUpdate,
    LostItemReportCreate,
    LostItemReportRead,
    NotificationPreferenceRead,
    NotificationPreferenceUpdate,
    OwnerChecklistItemRead,
    OwnerPayoutRead,
    PlatformHealthSnapshotRead,
    PriceTransparencySnapshotRead,
    PrivacyRequestCreate,
    PolicyViolationCreate,
    PolicyViolationDecision,
    PolicyViolationRead,
    PrivacyRequestRead,
    RentalContractVersionCreate,
    RentalContractVersionRead,
    ReviewReportCreate,
    ReviewReportRead,
    SeoLandingPageCreate,
    SeoLandingPageRead,
    SimilarCarsResponse,
    SmartFraudRuleCreate,
    SmartFraudRuleRead,
    TermsAcceptanceCreate,
    TermsAcceptanceRead,
    TollFeeDecision,
    TollFeeReportCreate,
    TollFeeReportRead,
    TrafficFineDecision,
    TrafficFineReportCreate,
    TrafficFineReportRead,
    TripExtensionDecision,
    TripExtensionRequestCreate,
    TripExtensionRequestRead,
    VehicleCalendarSyncCreate,
    UserReportCreate,
    UserReportRead,
    UserReportUpdate,
    VehicleCalendarSyncRead,
    VehicleCleanlinessScoreCreate,
    VehicleCleanlinessScoreRead,
    VehicleEligibilityRuleCreate,
    VehicleEligibilityRuleRead,
    VehicleIdentityCheckCreate,
    VehicleIdentityCheckRead,
    VehicleImmobilizationCreate,
    VehicleImmobilizationRead,
    VehicleImportJobCreate,
    VehicleImportJobRead,
    VehiclePlateHistoryRead,
    VehicleQualityScoreRead,
    VehicleReplacementDecision,
    VehicleSafetyChecklistRead,
    VehicleSafetyChecklistUpsert,
    VehicleUsagePolicyRead,
    VehicleUsagePolicyUpsert,
    VehicleReplacementOfferCreate,
    VehicleReplacementOfferRead,
    ActivityHeatmap,
    AvailabilityBlockRead,
    AvailabilityConflictRead,
    BlacklistEntryCreate,
    BlacklistEntryRead,
    BookingExtraCreate,
    BookingExtraRead,
    BookingTimelineEventRead,
    BusinessRentalAccountCreate,
    BusinessRentalAccountRead,
    CarRankingExplanation,
    ExtraDriverCreate,
    ExtraDriverDecision,
    ExtraDriverRead,
    ExtraServiceCreate,
    ExtraServiceRead,
    ExportReportCreate,
    ExportReportRead,
    ImpersonationSessionRead,
    ImpersonationStart,
    LateReturnAutomationRead,
    LongTermRentalRequestCreate,
    LongTermRentalRequestRead,
    MobileDeviceCreate,
    MobileDeviceRead,
    MobileSessionRead,
    NoShowCreate,
    NoShowRead,
    OwnerPublicProfileRead,
    OwnerQualityMetricRead,
    PricingRecommendationRead,
    ReasonCodeCreate,
    ReasonCodeRead,
    RenterTrustBadgeRead,
    SearchAlertCreate,
    SearchAlertRead,
    SeasonalDemandSignalCreate,
    SeasonalDemandSignalRead,
    WebhookDeliveryRead,
    WebhookEndpointCreate,
    WebhookEndpointRead,
    AdminAnalytics,
    AdminFinancialControl,
    BookingRead,
    CancellationPolicyRead,
    ContractSignature,
    DamageClaimCreate,
    DamageClaimDecision,
    DamageClaimRead,
    DamageClaimResponse,
    DepositChargeDecision,
    DepositTransactionRead,
    FavoriteCarRead,
    FleetCompanyCreate,
    FleetCompanyRead,
    GeoMarketRead,
    InsuranceProductCreate,
    InsuranceProductRead,
    LocalizationBundle,
    MaintenanceRecordCreate,
    MaintenanceRecordRead,
    ModerationQueueItemRead,
    OwnerAdvancedAnalytics,
    OwnerVerificationProfileRead,
    RecentlyViewedCarRead,
    RentalContractRead,
    ReviewRead,
    SavedSearchCreate,
    SavedSearchRead,
    SecurityDepositRead,
    SecurityEventRead,
    VehicleComparisonItem,
    AiPricingSuggestion,
    AiRecommendationRead,
    AuditLogRead,
    CommissionRuleCreate,
    CommissionRuleRead,
    ConversationCreate,
    ConversationRead,
    CouponCreate,
    CouponRead,
    DashboardSummary,
    DisputeCreate,
    DisputeRead,
    DisputeUpdate,
    DocumentDecision,
    DynamicPricingRuleCreate,
    DynamicPricingRuleRead,
    FraudSignalCreate,
    FraudSignalRead,
    KycCaseCreate,
    KycCaseRead,
    KycDecision,
    NotificationRead,
    OwnerAnalytics,
    SupportTicketCreate,
    SupportTicketRead,
    SupportTicketUpdate,
    UserRead,
    UserTrustProfileRead,
    UserTrustProfileUpdate,
    VehicleDecision,
    VehicleOperationalProfileRead,
    VehicleOperationalProfileUpsert,
    VerificationDocumentCreate,
    VerificationDocumentRead,
    WalletRead,
    WalletTransactionRead,
    ChatMessageCreate,
    ChatMessageRead,
)
from app.services.bookings import build_contract_snapshot, ensure_contract
from app.services.cars import serialize_car


router = APIRouter(prefix="/enterprise", tags=["enterprise"])
ADMIN_ROLES = (UserRole.admin, UserRole.super_admin)


def add_audit_log(
    db: Session,
    actor: User | None,
    action: str,
    entity_type: str,
    entity_id: str | int | None = None,
    metadata: dict | None = None,
) -> None:
    db.add(
        AuditLog(
            actor_id=actor.id if actor else None,
            action=action,
            entity_type=entity_type,
            entity_id=str(entity_id) if entity_id is not None else None,
            metadata_json=metadata,
        )
    )


def get_or_create_trust_profile(db: Session, user_id: int) -> UserTrustProfile:
    profile = db.query(UserTrustProfile).filter(UserTrustProfile.user_id == user_id).first()
    if profile:
        return profile
    profile = UserTrustProfile(user_id=user_id)
    db.add(profile)
    db.flush()
    return profile


def get_or_create_wallet(db: Session, user_id: int) -> Wallet:
    wallet = db.query(Wallet).filter(Wallet.user_id == user_id).first()
    if wallet:
        return wallet
    wallet = Wallet(user_id=user_id)
    db.add(wallet)
    db.flush()
    return wallet


def enum_counts(db: Session, model, column) -> dict:
    rows = db.query(column, func.count(model.id)).group_by(column).all()
    return {getattr(key, "value", str(key)): value for key, value in rows}


def assert_participant(current_user: User, conversation: Conversation) -> None:
    if current_user.role in ADMIN_ROLES:
        return
    if current_user.id not in {conversation.owner_id, conversation.renter_id}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Conversation belongs to another user")


def serialize_enterprise_booking(booking: Booking) -> BookingRead:
    data = BookingRead.model_validate(booking)
    pickup = next((item for item in booking.inspections if item.inspection_type == TripInspectionType.pickup), None)
    returned = next((item for item in booking.inspections if item.inspection_type == TripInspectionType.return_), None)
    return data.model_copy(
        update={
            "car": serialize_car(booking.car) if booking.car else None,
            "deposit_status": booking.security_deposit.status if booking.security_deposit else None,
            "insurance_name": booking.insurance_selection.name if booking.insurance_selection else None,
            "contract_url": booking.rental_contract.pdf_url if booking.rental_contract else None,
            "pickup_status": pickup.status if pickup else None,
            "return_status": returned.status if returned else None,
        }
    )


def assert_car_owner_or_admin(db: Session, car_id: int, current_user: User) -> Car:
    car = db.get(Car, car_id)
    if not car or (current_user.role not in ADMIN_ROLES and car.owner_id != current_user.id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Car not found")
    return car


def assert_booking_participant_or_admin(current_user: User, booking: Booking) -> None:
    if current_user.role in ADMIN_ROLES:
        return
    if current_user.id not in {booking.renter_id, booking.car.owner_id}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Booking belongs to another user")


def ensure_owner_verification_profile(db: Session, owner_id: int) -> OwnerVerificationProfile:
    profile = db.query(OwnerVerificationProfile).filter(OwnerVerificationProfile.owner_id == owner_id).first()
    if profile:
        return profile
    car_ids = [row[0] for row in db.query(Car.id).filter(Car.owner_id == owner_id).all()]
    completed = db.query(Booking).filter(Booking.car_id.in_(car_ids), Booking.status == BookingStatus.completed).count() if car_ids else 0
    ratings = db.query(Review.rating).filter(Review.car_id.in_(car_ids)).all() if car_ids else []
    average_rating = round(sum(row[0] for row in ratings) / len(ratings), 2) if ratings else None
    cancelled = db.query(Booking).filter(Booking.car_id.in_(car_ids), Booking.status == BookingStatus.cancelled).count() if car_ids else 0
    total = db.query(Booking).filter(Booking.car_id.in_(car_ids)).count() if car_ids else 0
    cancellation_rate = round(cancelled / total * 100, 2) if total else 0
    if completed >= 100 and cancellation_rate <= 3:
        level = OwnerVerificationLevel.fleet_partner
    elif completed >= 40 and average_rating and average_rating >= 4.7:
        level = OwnerVerificationLevel.premium_owner
    elif completed >= 15 and cancellation_rate <= 5:
        level = OwnerVerificationLevel.trusted_owner
    elif completed >= 1:
        level = OwnerVerificationLevel.verified_owner
    else:
        level = OwnerVerificationLevel.new_owner
    profile = OwnerVerificationProfile(
        owner_id=owner_id,
        level=level,
        completed_bookings=completed,
        average_rating=average_rating,
        cancellation_rate=cancellation_rate,
        response_time_minutes=42 if completed else 180,
        fraud_reports=db.query(FraudSignal).filter(FraudSignal.user_id == owner_id).count(),
    )
    db.add(profile)
    db.flush()
    return profile


def deposit_transaction(db: Session, deposit: SecurityDeposit, kind: DepositTransactionKind, amount_cents: int, actor: User, memo: str | None = None) -> DepositTransaction:
    item = DepositTransaction(deposit_id=deposit.id, kind=kind, amount_cents=amount_cents, created_by=actor.id, memo=memo)
    db.add(item)
    return item


def normalize_blacklist_value(value: str) -> str:
    return "".join(str(value).strip().lower().split())


def add_timeline_event(db: Session, booking: Booking, event_type: str, title: str, actor: User | None = None, metadata: dict | None = None) -> BookingTimelineEvent:
    event = BookingTimelineEvent(
        booking_id=booking.id,
        event_type=event_type,
        title=title,
        actor_id=actor.id if actor else None,
        metadata_json=metadata,
    )
    db.add(event)
    return event


def resolve_reason(db: Session, reason_code: str, category: str | None = None) -> ReasonCode | None:
    query = db.query(ReasonCode).filter(ReasonCode.code == reason_code, ReasonCode.active.is_(True))
    if category:
        query = query.filter(ReasonCode.category == category)
    return query.first()


def ensure_reason_code(db: Session, payload: ActionReason, category: str) -> None:
    if not resolve_reason(db, payload.reason_code, category):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Valid admin reason code is required")


def renter_trust_for(db: Session, renter_id: int) -> RenterTrustBadge:
    badge = db.query(RenterTrustBadge).filter(RenterTrustBadge.renter_id == renter_id).first()
    if badge:
        return badge
    completed = db.query(Booking).filter(Booking.renter_id == renter_id, Booking.status == BookingStatus.completed).count()
    damages = db.query(DamageClaim).filter(DamageClaim.renter_id == renter_id).count()
    late = db.query(Booking).filter(Booking.renter_id == renter_id, Booking.status == BookingStatus.late_return).count()
    docs = db.query(VerificationDocument).filter(VerificationDocument.user_id == renter_id, VerificationDocument.status.in_([DocumentStatus.valid, DocumentStatus.approved])).count()
    level = RenterTrustLevel.new_renter
    if completed >= 20 and damages == 0 and late == 0:
        level = RenterTrustLevel.premium_renter
    elif completed >= 8 and damages <= 1:
        level = RenterTrustLevel.trusted_renter
    elif docs:
        level = RenterTrustLevel.verified_renter
    badge = RenterTrustBadge(renter_id=renter_id, level=level, completed_bookings=completed, damage_claims=damages, late_returns=late, document_verified=bool(docs))
    db.add(badge)
    db.flush()
    return badge


def owner_quality_for(db: Session, owner_id: int) -> OwnerQualityMetric:
    metric = db.query(OwnerQualityMetric).filter(OwnerQualityMetric.owner_id == owner_id).first()
    if metric:
        return metric
    car_ids = [row[0] for row in db.query(Car.id).filter(Car.owner_id == owner_id).all()]
    total = db.query(Booking).filter(Booking.car_id.in_(car_ids)).count() if car_ids else 0
    completed = db.query(Booking).filter(Booking.car_id.in_(car_ids), Booking.status == BookingStatus.completed).count() if car_ids else 0
    cancelled = db.query(Booking).filter(Booking.car_id.in_(car_ids), Booking.status == BookingStatus.cancelled).count() if car_ids else 0
    disputes = db.query(Dispute).join(Booking, Dispute.booking_id == Booking.id).filter(Booking.car_id.in_(car_ids)).count() if car_ids else 0
    metric = OwnerQualityMetric(
        owner_id=owner_id,
        average_response_time_minutes=42 if completed else 180,
        booking_approval_time_minutes=55 if completed else 240,
        cancellation_rate=round(cancelled / total * 100, 2) if total else 0,
        acceptance_rate=round((total - cancelled) / total * 100, 2) if total else 100,
        completed_trips=completed,
        dispute_rate=round(disputes / max(total, 1) * 100, 2),
    )
    db.add(metric)
    db.flush()
    return metric


def rank_car(db: Session, car: Car) -> tuple[int, dict]:
    reviews = car.reviews or []
    rating = sum(review.rating for review in reviews) / len(reviews) if reviews else 4.0
    owner_metric = owner_quality_for(db, car.owner_id)
    price_factor = max(0, 100 - int(car.daily_rate_cents / 200))
    availability_factor = 100 if car.is_active else 0
    verification = ensure_owner_verification_profile(db, car.owner_id).level.value
    verification_factor = {"new_owner": 50, "verified_owner": 70, "trusted_owner": 84, "premium_owner": 92, "fleet_partner": 96}.get(verification, 60)
    factors = {
        "availability": availability_factor,
        "price_competitiveness": price_factor,
        "rating": int(rating * 20),
        "owner_response_time": max(0, 100 - owner_metric.average_response_time_minutes // 3),
        "low_cancellation_rate": max(0, 100 - int(owner_metric.cancellation_rate * 5)),
        "verification_level": verification_factor,
        "conversion_proxy": min(100, len(car.bookings or []) * 12 + 40),
        "user_preference": car.autonomy_score,
    }
    score = int(sum(factors.values()) / len(factors))
    return score, factors


@router.get("/admin/dashboard", response_model=DashboardSummary)
def admin_dashboard(
    db: Session = Depends(get_db),
    _: User = Depends(require_role(*ADMIN_ROLES)),
) -> DashboardSummary:
    gross_revenue = db.query(func.coalesce(func.sum(Payment.amount_cents), 0)).filter(Payment.status == PaymentStatus.paid).scalar()
    high_risk = db.query(FraudSignal).filter(FraudSignal.severity.in_([FraudSeverity.high, FraudSeverity.critical]), FraudSignal.resolved.is_(False)).count()
    pending_vehicles = db.query(VehicleOperationalProfile).filter(VehicleOperationalProfile.status == VehicleStatus.pending_approval).count()
    return DashboardSummary(
        users=db.query(User).count(),
        owners=db.query(User).filter(User.role == UserRole.owner).count(),
        renters=db.query(User).filter(User.role == UserRole.renter).count(),
        vehicles=db.query(Car).count(),
        bookings=db.query(Booking).count(),
        gross_revenue_cents=int(gross_revenue or 0),
        open_tickets=db.query(SupportTicket).filter(SupportTicket.status.in_([TicketStatus.open, TicketStatus.escalated])).count(),
        open_disputes=db.query(Dispute).filter(Dispute.status.in_([DisputeStatus.open, DisputeStatus.under_review])).count(),
        high_risk_signals=high_risk,
        pending_kyc=db.query(KycCase).filter(KycCase.status == KycStatus.pending).count(),
        pending_vehicle_approvals=pending_vehicles,
    )


@router.get("/admin/analytics", response_model=AdminAnalytics)
def admin_analytics(db: Session = Depends(get_db), _: User = Depends(require_role(*ADMIN_ROLES))) -> AdminAnalytics:
    return AdminAnalytics(
        revenue_by_status=enum_counts(db, Payment, Payment.status),
        users_by_role=enum_counts(db, User, User.role),
        booking_statuses=enum_counts(db, Booking, Booking.status),
        vehicle_statuses=enum_counts(db, VehicleOperationalProfile, VehicleOperationalProfile.status),
        risk_distribution=enum_counts(db, UserTrustProfile, UserTrustProfile.risk_level),
    )


@router.get("/admin/users", response_model=list[UserRead])
def admin_users(db: Session = Depends(get_db), _: User = Depends(require_role(*ADMIN_ROLES))) -> list[User]:
    return db.query(User).order_by(User.created_at.desc()).limit(250).all()


@router.patch("/admin/users/{user_id}/trust", response_model=UserTrustProfileRead)
def update_user_trust(
    user_id: int,
    payload: UserTrustProfileUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(*ADMIN_ROLES)),
) -> UserTrustProfile:
    if not db.get(User, user_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    profile = get_or_create_trust_profile(db, user_id)
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(profile, key, value)
    add_audit_log(db, current_user, "user.trust.updated", "user", user_id, payload.model_dump(exclude_unset=True))
    db.commit()
    db.refresh(profile)
    return profile


@router.get("/admin/kyc", response_model=list[KycCaseRead])
def admin_kyc_cases(db: Session = Depends(get_db), _: User = Depends(require_role(*ADMIN_ROLES))) -> list[KycCase]:
    return db.query(KycCase).order_by(KycCase.submitted_at.desc()).limit(250).all()


@router.patch("/admin/kyc/{case_id}/decision", response_model=KycCaseRead)
def decide_kyc(
    case_id: int,
    payload: KycDecision,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(*ADMIN_ROLES)),
) -> KycCase:
    case = db.get(KycCase, case_id)
    if not case:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="KYC case not found")
    case.status = payload.status
    case.score = payload.score
    case.rejection_reason = payload.rejection_reason if payload.status == KycStatus.rejected else None
    case.decided_by = current_user.id
    case.decided_at = datetime.utcnow()
    profile = get_or_create_trust_profile(db, case.user_id)
    profile.account_state = UserAccountState.active if payload.status == KycStatus.approved else UserAccountState.suspended
    profile.risk_score = max(0, 100 - payload.score)
    profile.risk_level = "low" if profile.risk_score < 35 else "medium" if profile.risk_score < 70 else "high"
    add_audit_log(db, current_user, "kyc.decision", "kyc_case", case_id, payload.model_dump())
    db.commit()
    db.refresh(case)
    return case


@router.patch("/admin/documents/{document_id}/decision", response_model=VerificationDocumentRead)
def decide_document(
    document_id: int,
    payload: DocumentDecision,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(*ADMIN_ROLES)),
) -> VerificationDocument:
    document = db.get(VerificationDocument, document_id)
    if not document:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")
    document.status = payload.status
    document.rejection_reason = payload.rejection_reason if payload.status == DocumentStatus.rejected else None
    document.reviewed_by = current_user.id
    document.reviewed_at = datetime.utcnow()
    if document.car_id and payload.status in {DocumentStatus.expired, DocumentStatus.rejected}:
        car = db.get(Car, document.car_id)
        if car:
            car.is_active = False
        profile = db.query(VehicleOperationalProfile).filter(VehicleOperationalProfile.car_id == document.car_id).first()
        if profile:
            profile.status = VehicleStatus.suspended
        db.add(
            ModerationQueueItem(
                queue_type="expired_documents",
                entity_type="verification_document",
                entity_id=str(document.id),
                priority="high",
                summary=f"Vehicle document {document.kind.value} requires re-upload",
                metadata_json={"car_id": document.car_id, "status": payload.status.value},
            )
        )
    add_audit_log(db, current_user, "document.decision", "verification_document", document_id, payload.model_dump())
    db.commit()
    db.refresh(document)
    return document


@router.get("/admin/vehicles/pending", response_model=list[VehicleOperationalProfileRead])
def pending_vehicle_profiles(db: Session = Depends(get_db), _: User = Depends(require_role(*ADMIN_ROLES))) -> list[VehicleOperationalProfile]:
    return db.query(VehicleOperationalProfile).filter(VehicleOperationalProfile.status == VehicleStatus.pending_approval).all()


@router.patch("/admin/vehicles/{car_id}/decision", response_model=VehicleOperationalProfileRead)
def decide_vehicle(
    car_id: int,
    payload: VehicleDecision,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(*ADMIN_ROLES)),
) -> VehicleOperationalProfile:
    car = db.get(Car, car_id)
    if not car:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Car not found")
    profile = db.query(VehicleOperationalProfile).filter(VehicleOperationalProfile.car_id == car_id).first()
    if not profile:
        profile = VehicleOperationalProfile(car_id=car_id)
        db.add(profile)
    profile.status = payload.status
    profile.rejection_reason = payload.rejection_reason if payload.status == VehicleStatus.rejected else None
    if payload.status in {VehicleStatus.approved, VehicleStatus.active}:
        profile.approved_by = current_user.id
        profile.approved_at = datetime.utcnow()
    add_audit_log(db, current_user, "vehicle.decision", "car", car_id, payload.model_dump())
    db.commit()
    db.refresh(profile)
    return profile


@router.get("/admin/fraud", response_model=list[FraudSignalRead])
def admin_fraud_signals(db: Session = Depends(get_db), _: User = Depends(require_role(*ADMIN_ROLES))) -> list[FraudSignal]:
    return db.query(FraudSignal).order_by(FraudSignal.created_at.desc()).limit(250).all()


@router.post("/admin/fraud", response_model=FraudSignalRead, status_code=status.HTTP_201_CREATED)
def create_fraud_signal(
    payload: FraudSignalCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(*ADMIN_ROLES)),
) -> FraudSignal:
    signal = FraudSignal(**payload.model_dump())
    db.add(signal)
    add_audit_log(db, current_user, "fraud.signal.created", "fraud_signal", None, payload.model_dump())
    db.commit()
    db.refresh(signal)
    return signal


@router.get("/admin/audit-logs", response_model=list[AuditLogRead])
def audit_logs(db: Session = Depends(get_db), _: User = Depends(require_role(*ADMIN_ROLES))) -> list[AuditLog]:
    return db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(500).all()


@router.post("/admin/coupons", response_model=CouponRead, status_code=status.HTTP_201_CREATED)
def create_coupon(
    payload: CouponCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(*ADMIN_ROLES)),
) -> Coupon:
    coupon = Coupon(**payload.model_dump(), code=payload.code.upper())
    db.add(coupon)
    add_audit_log(db, current_user, "coupon.created", "coupon", payload.code.upper(), payload.model_dump())
    db.commit()
    db.refresh(coupon)
    return coupon


@router.get("/admin/coupons", response_model=list[CouponRead])
def list_coupons(db: Session = Depends(get_db), _: User = Depends(require_role(*ADMIN_ROLES))) -> list[Coupon]:
    return db.query(Coupon).order_by(Coupon.created_at.desc()).all()


@router.post("/admin/commission-rules", response_model=CommissionRuleRead, status_code=status.HTTP_201_CREATED)
def create_commission_rule(
    payload: CommissionRuleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(*ADMIN_ROLES)),
) -> CommissionRule:
    rule = CommissionRule(**payload.model_dump())
    db.add(rule)
    add_audit_log(db, current_user, "commission_rule.created", "commission_rule", None, payload.model_dump())
    db.commit()
    db.refresh(rule)
    return rule


@router.get("/admin/commission-rules", response_model=list[CommissionRuleRead])
def list_commission_rules(db: Session = Depends(get_db), _: User = Depends(require_role(*ADMIN_ROLES))) -> list[CommissionRule]:
    return db.query(CommissionRule).all()


@router.post("/compliance/kyc", response_model=KycCaseRead, status_code=status.HTTP_201_CREATED)
def submit_kyc(
    payload: KycCaseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> KycCase:
    case = KycCase(user_id=current_user.id, provider=payload.provider, notes=payload.notes)
    db.add(case)
    get_or_create_trust_profile(db, current_user.id)
    add_audit_log(db, current_user, "kyc.submitted", "kyc_case", None, payload.model_dump())
    db.commit()
    db.refresh(case)
    return case


@router.get("/compliance/kyc/me", response_model=list[KycCaseRead])
def my_kyc_cases(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> list[KycCase]:
    return db.query(KycCase).filter(KycCase.user_id == current_user.id).order_by(KycCase.submitted_at.desc()).all()


@router.post("/compliance/documents", response_model=VerificationDocumentRead, status_code=status.HTTP_201_CREATED)
def submit_document(
    payload: VerificationDocumentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> VerificationDocument:
    if payload.car_id:
        car = db.get(Car, payload.car_id)
        if not car or (car.owner_id != current_user.id and current_user.role not in ADMIN_ROLES):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Car not found")
    document = VerificationDocument(user_id=current_user.id, **payload.model_dump())
    db.add(document)
    add_audit_log(db, current_user, "document.submitted", "verification_document", None, payload.model_dump())
    db.commit()
    db.refresh(document)
    return document


@router.get("/compliance/documents", response_model=list[VerificationDocumentRead])
def my_documents(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> list[VerificationDocument]:
    query = db.query(VerificationDocument).order_by(VerificationDocument.created_at.desc())
    if current_user.role not in ADMIN_ROLES:
        query = query.filter(VerificationDocument.user_id == current_user.id)
    return query.limit(250).all()


@router.put("/owner/vehicles/{car_id}/profile", response_model=VehicleOperationalProfileRead)
def upsert_vehicle_profile(
    car_id: int,
    payload: VehicleOperationalProfileUpsert,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.owner, *ADMIN_ROLES)),
) -> VehicleOperationalProfile:
    car = db.get(Car, car_id)
    if not car or (car.owner_id != current_user.id and current_user.role not in ADMIN_ROLES):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Car not found")
    profile = db.query(VehicleOperationalProfile).filter(VehicleOperationalProfile.car_id == car_id).first()
    if not profile:
        profile = VehicleOperationalProfile(car_id=car_id)
        db.add(profile)
    for key, value in payload.model_dump().items():
        setattr(profile, key, value)
    profile.approved_by = None
    profile.approved_at = None
    profile.rejection_reason = None
    add_audit_log(db, current_user, "vehicle.profile.upserted", "car", car_id, payload.model_dump())
    db.commit()
    db.refresh(profile)
    return profile


@router.get("/owner/vehicles/{car_id}/profile", response_model=VehicleOperationalProfileRead | None)
def get_vehicle_profile(
    car_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.owner, *ADMIN_ROLES)),
) -> VehicleOperationalProfile | None:
    car = db.get(Car, car_id)
    if not car or (car.owner_id != current_user.id and current_user.role not in ADMIN_ROLES):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Car not found")
    return db.query(VehicleOperationalProfile).filter(VehicleOperationalProfile.car_id == car_id).first()


@router.post("/owner/pricing-rules", response_model=DynamicPricingRuleRead, status_code=status.HTTP_201_CREATED)
def create_pricing_rule(
    payload: DynamicPricingRuleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.owner, *ADMIN_ROLES)),
) -> DynamicPricingRule:
    if payload.car_id:
        car = db.get(Car, payload.car_id)
        if not car or (car.owner_id != current_user.id and current_user.role not in ADMIN_ROLES):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Car not found")
    rule = DynamicPricingRule(owner_id=current_user.id if current_user.role == UserRole.owner else None, **payload.model_dump())
    db.add(rule)
    add_audit_log(db, current_user, "pricing_rule.created", "dynamic_pricing_rule", None, payload.model_dump())
    db.commit()
    db.refresh(rule)
    return rule


@router.get("/owner/pricing-rules", response_model=list[DynamicPricingRuleRead])
def list_pricing_rules(db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.owner, *ADMIN_ROLES))) -> list[DynamicPricingRule]:
    query = db.query(DynamicPricingRule).order_by(DynamicPricingRule.created_at.desc())
    if current_user.role == UserRole.owner:
        query = query.filter(DynamicPricingRule.owner_id == current_user.id)
    return query.all()


@router.get("/owner/analytics", response_model=OwnerAnalytics)
def owner_analytics(db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.owner))) -> OwnerAnalytics:
    car_ids = [car.id for car in db.query(Car.id).filter(Car.owner_id == current_user.id).all()]
    bookings_query = db.query(Booking).filter(Booking.car_id.in_(car_ids)) if car_ids else db.query(Booking).filter(False)
    gross = bookings_query.with_entities(func.coalesce(func.sum(Booking.total_cents), 0)).scalar() or 0
    ratings = db.query(Review.rating).filter(Review.car_id.in_(car_ids)).all() if car_ids else []
    average_rating = round(sum(row[0] for row in ratings) / len(ratings), 2) if ratings else None
    return OwnerAnalytics(
        vehicles=len(car_ids),
        bookings=bookings_query.count(),
        gross_revenue_cents=int(gross),
        occupancy_rate=0.0 if not car_ids else min(100.0, round(bookings_query.count() / max(len(car_ids) * 30, 1) * 100, 2)),
        average_rating=average_rating,
        open_support_tickets=db.query(SupportTicket).filter(SupportTicket.user_id == current_user.id, SupportTicket.status != TicketStatus.closed).count(),
    )


@router.get("/wallet/me", response_model=WalletRead)
def my_wallet(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> Wallet:
    wallet = get_or_create_wallet(db, current_user.id)
    db.commit()
    db.refresh(wallet)
    return wallet


@router.get("/wallet/me/transactions", response_model=list[WalletTransactionRead])
def my_wallet_transactions(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> list[WalletTransaction]:
    wallet = get_or_create_wallet(db, current_user.id)
    return db.query(WalletTransaction).filter(WalletTransaction.wallet_id == wallet.id).order_by(WalletTransaction.created_at.desc()).limit(100).all()


@router.post("/support/tickets", response_model=SupportTicketRead, status_code=status.HTTP_201_CREATED)
def create_ticket(payload: SupportTicketCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> SupportTicket:
    ticket = SupportTicket(user_id=current_user.id, **payload.model_dump())
    db.add(ticket)
    add_audit_log(db, current_user, "support.ticket.created", "support_ticket", None, payload.model_dump())
    db.commit()
    db.refresh(ticket)
    return ticket


@router.get("/support/tickets", response_model=list[SupportTicketRead])
def list_tickets(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> list[SupportTicket]:
    query = db.query(SupportTicket).order_by(SupportTicket.created_at.desc())
    if current_user.role not in ADMIN_ROLES:
        query = query.filter(SupportTicket.user_id == current_user.id)
    return query.limit(250).all()


@router.patch("/support/tickets/{ticket_id}", response_model=SupportTicketRead)
def update_ticket(
    ticket_id: int,
    payload: SupportTicketUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(*ADMIN_ROLES)),
) -> SupportTicket:
    ticket = db.get(SupportTicket, ticket_id)
    if not ticket:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ticket not found")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(ticket, key, value)
    add_audit_log(db, current_user, "support.ticket.updated", "support_ticket", ticket_id, payload.model_dump(exclude_unset=True))
    db.commit()
    db.refresh(ticket)
    return ticket


@router.post("/disputes", response_model=DisputeRead, status_code=status.HTTP_201_CREATED)
def create_dispute(payload: DisputeCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> Dispute:
    booking = db.get(Booking, payload.booking_id)
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    if current_user.role not in ADMIN_ROLES and current_user.id not in {booking.renter_id, booking.car.owner_id}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Booking belongs to another user")
    dispute = Dispute(user_id=current_user.id, **payload.model_dump())
    db.add(dispute)
    add_audit_log(db, current_user, "dispute.created", "booking", payload.booking_id, payload.model_dump())
    db.commit()
    db.refresh(dispute)
    return dispute


@router.get("/disputes", response_model=list[DisputeRead])
def list_disputes(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> list[Dispute]:
    query = db.query(Dispute).order_by(Dispute.created_at.desc())
    if current_user.role not in ADMIN_ROLES:
        query = query.filter(Dispute.user_id == current_user.id)
    return query.limit(250).all()


@router.patch("/disputes/{dispute_id}", response_model=DisputeRead)
def update_dispute(
    dispute_id: int,
    payload: DisputeUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(*ADMIN_ROLES)),
) -> Dispute:
    dispute = db.get(Dispute, dispute_id)
    if not dispute:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dispute not found")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(dispute, key, value)
    if payload.status in {DisputeStatus.closed, DisputeStatus.refunded, DisputeStatus.accepted, DisputeStatus.rejected}:
        dispute.resolved_at = datetime.utcnow()
    add_audit_log(db, current_user, "dispute.updated", "dispute", dispute_id, payload.model_dump(exclude_unset=True))
    db.commit()
    db.refresh(dispute)
    return dispute


@router.get("/notifications", response_model=list[NotificationRead])
def notifications(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> list[Notification]:
    return db.query(Notification).filter(Notification.user_id == current_user.id).order_by(Notification.created_at.desc()).limit(100).all()


@router.post("/conversations", response_model=ConversationRead, status_code=status.HTTP_201_CREATED)
def create_conversation(payload: ConversationCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> Conversation:
    if current_user.role not in ADMIN_ROLES and current_user.id not in {payload.owner_id, payload.renter_id}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cannot create conversation for other users")
    conversation = Conversation(**payload.model_dump())
    db.add(conversation)
    add_audit_log(db, current_user, "conversation.created", "conversation", None, payload.model_dump())
    db.commit()
    db.refresh(conversation)
    return conversation


@router.get("/conversations", response_model=list[ConversationRead])
def list_conversations(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> list[Conversation]:
    query = db.query(Conversation).order_by(Conversation.created_at.desc())
    if current_user.role not in ADMIN_ROLES:
        query = query.filter((Conversation.owner_id == current_user.id) | (Conversation.renter_id == current_user.id))
    return query.limit(100).all()


@router.post("/conversations/{conversation_id}/messages", response_model=ChatMessageRead, status_code=status.HTTP_201_CREATED)
def send_message(
    conversation_id: int,
    payload: ChatMessageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ChatMessage:
    conversation = db.get(Conversation, conversation_id)
    if not conversation:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")
    assert_participant(current_user, conversation)
    message = ChatMessage(conversation_id=conversation_id, sender_id=current_user.id, **payload.model_dump())
    db.add(message)
    db.commit()
    db.refresh(message)
    return message


@router.get("/conversations/{conversation_id}/messages", response_model=list[ChatMessageRead])
def list_messages(conversation_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> list[ChatMessage]:
    conversation = db.get(Conversation, conversation_id)
    if not conversation:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")
    assert_participant(current_user, conversation)
    return db.query(ChatMessage).filter(ChatMessage.conversation_id == conversation_id).order_by(ChatMessage.created_at.asc()).limit(250).all()




@router.post("/admin/impersonation", response_model=ImpersonationSessionRead, status_code=status.HTTP_201_CREATED)
def start_impersonation(
    payload: ImpersonationStart,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.super_admin)),
) -> ImpersonationSessionRead:
    target = db.get(User, payload.target_user_id)
    if not target:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Target user not found")
    session = AdminImpersonationSession(admin_id=current_user.id, target_user_id=target.id, reason=payload.reason, read_only=True)
    db.add(session)
    db.flush()
    add_audit_log(db, current_user, "impersonation.started", "user", target.id, {"reason": payload.reason, "session_id": session.id})
    db.commit()
    db.refresh(session)
    token = create_access_token(
        str(target.id),
        {
            "role": target.role.value,
            "impersonated_by": current_user.id,
            "impersonation_session_id": session.id,
            "impersonation_read_only": True,
        },
    )
    return ImpersonationSessionRead.model_validate(session).model_copy(update={"access_token": token})


@router.patch("/admin/impersonation/{session_id}/end", response_model=ImpersonationSessionRead)
def end_impersonation(session_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.super_admin))) -> AdminImpersonationSession:
    session = db.get(AdminImpersonationSession, session_id)
    if not session or session.admin_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Impersonation session not found")
    session.status = ImpersonationStatus.ended
    session.ended_at = datetime.utcnow()
    add_audit_log(db, current_user, "impersonation.ended", "impersonation_session", session_id, {"target_user_id": session.target_user_id})
    db.commit()
    db.refresh(session)
    return session


@router.get("/admin/impersonation", response_model=list[ImpersonationSessionRead])
def impersonation_sessions(db: Session = Depends(get_db), _: User = Depends(require_role(UserRole.super_admin))) -> list[AdminImpersonationSession]:
    return db.query(AdminImpersonationSession).order_by(AdminImpersonationSession.started_at.desc()).limit(100).all()


@router.post("/admin/blacklist", response_model=BlacklistEntryRead, status_code=status.HTTP_201_CREATED)
def create_blacklist_entry(payload: BlacklistEntryCreate, db: Session = Depends(get_db), current_user: User = Depends(require_role(*ADMIN_ROLES))) -> BlacklistEntry:
    entry = BlacklistEntry(
        subject_type=payload.subject_type,
        value=payload.value,
        normalized_value=normalize_blacklist_value(payload.value),
        reason=payload.reason,
        created_by=current_user.id,
        expires_at=payload.expires_at,
    )
    db.add(entry)
    add_audit_log(db, current_user, "blacklist.created", "blacklist_entry", None, payload.model_dump())
    db.commit()
    db.refresh(entry)
    return entry


@router.get("/admin/blacklist", response_model=list[BlacklistEntryRead])
def blacklist_entries(db: Session = Depends(get_db), _: User = Depends(require_role(*ADMIN_ROLES))) -> list[BlacklistEntry]:
    return db.query(BlacklistEntry).order_by(BlacklistEntry.created_at.desc()).limit(250).all()


@router.patch("/admin/blacklist/{entry_id}/deactivate", response_model=BlacklistEntryRead)
def deactivate_blacklist_entry(entry_id: int, payload: ActionReason, db: Session = Depends(get_db), current_user: User = Depends(require_role(*ADMIN_ROLES))) -> BlacklistEntry:
    ensure_reason_code(db, payload, "user")
    entry = db.get(BlacklistEntry, entry_id)
    if not entry:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Blacklist entry not found")
    entry.active = False
    add_audit_log(db, current_user, "blacklist.deactivated", "blacklist_entry", entry_id, payload.model_dump())
    db.commit()
    db.refresh(entry)
    return entry


@router.post("/bookings/{booking_id}/no-show", response_model=NoShowRead, status_code=status.HTTP_201_CREATED)
def mark_no_show(booking_id: int, payload: NoShowCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> NoShowRecord:
    booking = db.get(Booking, booking_id)
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    assert_booking_participant_or_admin(current_user, booking)
    if current_user.role == UserRole.renter:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Renters cannot mark themselves no-show")
    record = NoShowRecord(
        booking_id=booking.id,
        renter_id=booking.renter_id,
        owner_id=booking.car.owner_id,
        fee_cents=payload.fee_cents,
        admin_review_required=payload.admin_review_required,
        marked_by=current_user.id,
        reason=payload.reason,
    )
    db.add(record)
    booking.status = BookingStatus.no_show
    booking.no_show_fee_cents = payload.fee_cents
    booking.extra_fee_cents += payload.fee_cents
    booking.total_cents += payload.fee_cents
    booking.car.is_active = True
    profile = get_or_create_trust_profile(db, booking.renter_id)
    profile.risk_score = min(100, profile.risk_score + 15)
    profile.risk_level = "high" if profile.risk_score >= 70 else "medium"
    db.add(ModerationQueueItem(queue_type="no_shows", entity_type="booking", entity_id=str(booking.id), priority="normal", summary=f"No-show recorded for booking #{booking.id}", metadata_json={"fee_cents": payload.fee_cents}))
    db.add(Notification(user_id=booking.car.owner_id, channel=NotificationChannel.in_app, title="Renter marked no-show", body=f"Booking #{booking.id} is marked no-show.", metadata_json={"booking_id": booking.id}))
    add_timeline_event(db, booking, "renter.no_show", "Renter marked no-show", current_user, {"fee_cents": payload.fee_cents})
    db.commit()
    db.refresh(record)
    return record


@router.get("/bookings/no-shows", response_model=list[NoShowRead])
def list_no_shows(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> list[NoShowRecord]:
    query = db.query(NoShowRecord).order_by(NoShowRecord.created_at.desc())
    if current_user.role == UserRole.owner:
        query = query.filter(NoShowRecord.owner_id == current_user.id)
    elif current_user.role == UserRole.renter:
        query = query.filter(NoShowRecord.renter_id == current_user.id)
    elif current_user.role not in ADMIN_ROLES:
        query = query.filter(False)
    return query.limit(250).all()


@router.patch("/bookings/{booking_id}/late-return/automation", response_model=LateReturnAutomationRead)
def run_late_return_automation(booking_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.owner, *ADMIN_ROLES))) -> LateReturnAutomationRead:
    booking = db.get(Booking, booking_id)
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    assert_booking_participant_or_admin(current_user, booking)
    now = datetime.utcnow()
    scheduled = booking.scheduled_return_at or datetime.combine(booking.end_date, datetime.min.time())
    hours_late = max(0, int((now - scheduled).total_seconds() // 3600))
    reminder_sent = now >= scheduled - timedelta(hours=4)
    warning_sent = hours_late > 0
    admin_notified = hours_late >= 12
    calculated_fee = hours_late * max(2500, int(booking.car.daily_rate_cents / 8))
    if hours_late:
        booking.status = BookingStatus.late_return
        booking.late_return_fee_cents = calculated_fee
        booking.blocked_until_resolved = True
        profile = get_or_create_trust_profile(db, booking.renter_id)
        profile.account_state = UserAccountState.suspended
        profile.risk_score = min(100, profile.risk_score + min(30, hours_late * 2))
        db.add(Notification(user_id=booking.renter_id, channel=NotificationChannel.in_app, title="Late return warning", body="Your trip return time has passed.", metadata_json={"booking_id": booking.id, "hours_late": hours_late}))
        db.add(Notification(user_id=booking.car.owner_id, channel=NotificationChannel.in_app, title="Vehicle return is late", body=f"Booking #{booking.id} is {hours_late} hours late.", metadata_json={"booking_id": booking.id}))
        if admin_notified:
            db.add(ModerationQueueItem(queue_type="late_returns", entity_type="booking", entity_id=str(booking.id), priority="high", summary=f"Booking #{booking.id} is very late", metadata_json={"hours_late": hours_late}))
        add_timeline_event(db, booking, "return.late", "Late return automation triggered", current_user, {"hours_late": hours_late, "fee_cents": calculated_fee})
    db.commit()
    db.refresh(booking)
    return LateReturnAutomationRead(booking=serialize_enterprise_booking(booking), reminder_sent=reminder_sent, warning_sent=warning_sent, admin_notified=admin_notified, calculated_fee_cents=calculated_fee, hours_late=hours_late)


@router.post("/owner/extras", response_model=ExtraServiceRead, status_code=status.HTTP_201_CREATED)
def create_extra_service(payload: ExtraServiceCreate, db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.owner, *ADMIN_ROLES))) -> ExtraService:
    if payload.car_id:
        assert_car_owner_or_admin(db, payload.car_id, current_user)
    service = ExtraService(owner_id=current_user.id, **payload.model_dump())
    db.add(service)
    add_audit_log(db, current_user, "extra_service.created", "extra_service", None, payload.model_dump())
    db.commit()
    db.refresh(service)
    return service


@router.get("/owner/extras", response_model=list[ExtraServiceRead])
def owner_extra_services(db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.owner, *ADMIN_ROLES))) -> list[ExtraService]:
    query = db.query(ExtraService).order_by(ExtraService.created_at.desc())
    if current_user.role == UserRole.owner:
        query = query.filter(ExtraService.owner_id == current_user.id)
    return query.limit(250).all()


@router.get("/marketplace/extras", response_model=list[ExtraServiceRead])
def marketplace_extra_services(car_id: int | None = None, db: Session = Depends(get_db)) -> list[ExtraService]:
    query = db.query(ExtraService).filter(ExtraService.available.is_(True)).order_by(ExtraService.price_cents.asc())
    if car_id is not None:
        query = query.filter(ExtraService.car_id == car_id)
    return query.limit(100).all()


@router.post("/bookings/{booking_id}/extras", response_model=BookingExtraRead, status_code=status.HTTP_201_CREATED)
def add_booking_extra(booking_id: int, payload: BookingExtraCreate, db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.renter))) -> BookingExtra:
    booking = db.get(Booking, booking_id)
    if not booking or booking.renter_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    service = db.get(ExtraService, payload.extra_service_id)
    if not service or not service.available or service.owner_id != booking.car.owner_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Extra service not found")
    total = service.price_cents * payload.quantity
    extra = BookingExtra(booking_id=booking.id, extra_service_id=service.id, quantity=payload.quantity, total_cents=total)
    booking.extra_fee_cents += total
    booking.total_cents += total
    db.add(extra)
    add_timeline_event(db, booking, "extra.added", f"Extra added: {service.name}", current_user, {"total_cents": total})
    db.commit()
    db.refresh(extra)
    return extra


@router.get("/bookings/{booking_id}/extras", response_model=list[BookingExtraRead])
def booking_extras(booking_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> list[BookingExtra]:
    booking = db.get(Booking, booking_id)
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    assert_booking_participant_or_admin(current_user, booking)
    return db.query(BookingExtra).filter(BookingExtra.booking_id == booking.id).order_by(BookingExtra.created_at.desc()).all()


@router.post("/bookings/{booking_id}/extra-drivers", response_model=ExtraDriverRead, status_code=status.HTTP_201_CREATED)
def add_extra_driver(booking_id: int, payload: ExtraDriverCreate, db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.renter))) -> ExtraDriver:
    booking = db.get(Booking, booking_id)
    if not booking or booking.renter_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    driver = ExtraDriver(booking_id=booking.id, renter_id=current_user.id, **payload.model_dump(), status=ExtraDriverStatus.owner_review)
    booking.extra_fee_cents += payload.fee_cents
    booking.total_cents += payload.fee_cents
    db.add(driver)
    db.add(Notification(user_id=booking.car.owner_id, channel=NotificationChannel.in_app, title="Extra driver request", body=payload.full_name, metadata_json={"booking_id": booking.id}))
    add_timeline_event(db, booking, "extra_driver.requested", f"Extra driver requested: {payload.full_name}", current_user)
    db.commit()
    db.refresh(driver)
    return driver


@router.patch("/extra-drivers/{driver_id}/decision", response_model=ExtraDriverRead)
def decide_extra_driver(driver_id: int, payload: ExtraDriverDecision, db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.owner, *ADMIN_ROLES))) -> ExtraDriver:
    driver = db.get(ExtraDriver, driver_id)
    if not driver:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Extra driver not found")
    assert_booking_participant_or_admin(current_user, driver.booking)
    driver.status = payload.status
    driver.owner_approved = payload.owner_approved
    driver.insurance_validated = payload.insurance_validated
    add_timeline_event(db, driver.booking, "extra_driver.decision", f"Extra driver {payload.status.value}", current_user, payload.model_dump())
    db.commit()
    db.refresh(driver)
    return driver


@router.get("/bookings/{booking_id}/extra-drivers", response_model=list[ExtraDriverRead])
def booking_extra_drivers(booking_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> list[ExtraDriver]:
    booking = db.get(Booking, booking_id)
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    assert_booking_participant_or_admin(current_user, booking)
    return db.query(ExtraDriver).filter(ExtraDriver.booking_id == booking.id).order_by(ExtraDriver.created_at.desc()).all()


@router.post("/business/accounts", response_model=BusinessRentalAccountRead, status_code=status.HTTP_201_CREATED)
def create_business_account(payload: BusinessRentalAccountCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> BusinessRentalAccount:
    account = BusinessRentalAccount(**payload.model_dump())
    db.add(account)
    db.flush()
    db.add(BusinessRentalEmployee(account_id=account.id, user_id=current_user.id, role_name="admin"))
    db.add(ModerationQueueItem(queue_type="business_accounts", entity_type="business_rental_account", entity_id=str(account.id), priority="normal", summary=f"Business account approval needed: {account.company_name}"))
    db.commit()
    db.refresh(account)
    return account


@router.get("/business/accounts", response_model=list[BusinessRentalAccountRead])
def business_accounts(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> list[BusinessRentalAccount]:
    if current_user.role in ADMIN_ROLES:
        return db.query(BusinessRentalAccount).order_by(BusinessRentalAccount.created_at.desc()).limit(250).all()
    account_ids = [row[0] for row in db.query(BusinessRentalEmployee.account_id).filter(BusinessRentalEmployee.user_id == current_user.id, BusinessRentalEmployee.active.is_(True)).all()]
    return db.query(BusinessRentalAccount).filter(BusinessRentalAccount.id.in_(account_ids)).all() if account_ids else []


@router.patch("/admin/business/accounts/{account_id}/decision", response_model=BusinessRentalAccountRead)
def decide_business_account(account_id: int, payload: ActionReason, db: Session = Depends(get_db), current_user: User = Depends(require_role(*ADMIN_ROLES))) -> BusinessRentalAccount:
    ensure_reason_code(db, payload, "user")
    account = db.get(BusinessRentalAccount, account_id)
    if not account:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Business account not found")
    account.status = BusinessRentalStatus.approved
    account.approved_by = current_user.id
    account.approved_at = datetime.utcnow()
    add_audit_log(db, current_user, "business_account.approved", "business_rental_account", account_id, payload.model_dump())
    db.commit()
    db.refresh(account)
    return account


@router.post("/long-term-rentals", response_model=LongTermRentalRequestRead, status_code=status.HTTP_201_CREATED)
def create_long_term_rental(payload: LongTermRentalRequestCreate, db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.renter))) -> LongTermRentalRequest:
    car = db.get(Car, payload.car_id)
    if not car or not car.is_active:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Car not found")
    request = LongTermRentalRequest(renter_id=current_user.id, **payload.model_dump())
    db.add(request)
    db.add(Notification(user_id=car.owner_id, channel=NotificationChannel.in_app, title="Long-term rental request", body=f"{current_user.full_name} requested {car.make} {car.model}.", metadata_json={"car_id": car.id}))
    db.commit()
    db.refresh(request)
    return request


@router.patch("/long-term-rentals/{request_id}/renew", response_model=LongTermRentalRequestRead)
def request_long_term_renewal(request_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.renter))) -> LongTermRentalRequest:
    request = db.get(LongTermRentalRequest, request_id)
    if not request or request.renter_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Long-term rental not found")
    request.renewal_requested = True
    request.status = LongTermRentalStatus.renewal_requested
    db.commit()
    db.refresh(request)
    return request


@router.get("/long-term-rentals", response_model=list[LongTermRentalRequestRead])
def list_long_term_rentals(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> list[LongTermRentalRequest]:
    query = db.query(LongTermRentalRequest).order_by(LongTermRentalRequest.created_at.desc())
    if current_user.role == UserRole.renter:
        query = query.filter(LongTermRentalRequest.renter_id == current_user.id)
    elif current_user.role == UserRole.owner:
        query = query.join(Car, LongTermRentalRequest.car_id == Car.id).filter(Car.owner_id == current_user.id)
    elif current_user.role not in ADMIN_ROLES:
        query = query.filter(False)
    return query.limit(250).all()


@router.post("/admin/demand-signals", response_model=SeasonalDemandSignalRead, status_code=status.HTTP_201_CREATED)
def create_demand_signal(payload: SeasonalDemandSignalCreate, db: Session = Depends(get_db), current_user: User = Depends(require_role(*ADMIN_ROLES))) -> SeasonalDemandSignal:
    signal = SeasonalDemandSignal(**payload.model_dump())
    db.add(signal)
    add_audit_log(db, current_user, "demand_signal.created", "seasonal_demand_signal", None, payload.model_dump())
    db.commit()
    db.refresh(signal)
    return signal


@router.get("/owner/demand-calendar", response_model=list[SeasonalDemandSignalRead])
def owner_demand_calendar(city: str | None = None, db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.owner, *ADMIN_ROLES))) -> list[SeasonalDemandSignal]:
    query = db.query(SeasonalDemandSignal).order_by(SeasonalDemandSignal.start_date.asc())
    if city:
        query = query.filter(SeasonalDemandSignal.city.ilike(f"%{city}%"))
    return query.limit(250).all()


@router.get("/owner/pricing-recommendations", response_model=list[PricingRecommendationRead])
def owner_pricing_recommendations(db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.owner, *ADMIN_ROLES))) -> list[PricingRecommendation]:
    query = db.query(PricingRecommendation).order_by(PricingRecommendation.created_at.desc())
    if current_user.role == UserRole.owner:
        query = query.filter(PricingRecommendation.owner_id == current_user.id)
    return query.limit(100).all()


@router.post("/owner/pricing-recommendations/generate", response_model=list[PricingRecommendationRead])
def generate_pricing_recommendations(db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.owner))) -> list[PricingRecommendation]:
    cars = db.query(Car).filter(Car.owner_id == current_user.id).all()
    created = []
    for car in cars:
        score, factors = rank_car(db, car)
        if car.daily_rate_cents < 6000:
            message = "Your price is lower than similar cars. Consider increasing it for peak dates."
            delta = 15
        elif not factors.get("owner_response_time") or factors["owner_response_time"] < 70:
            message = "Cars with faster owner responses rank higher in search."
            delta = 0
        elif car.deposit_cents if hasattr(car, "deposit_cents") else False:
            message = "Your car has low bookings because deposit may be too high."
            delta = -10
        else:
            message = "Cars with delivery enabled get more bookings in this city."
            delta = 8
        rec = PricingRecommendation(car_id=car.id, owner_id=current_user.id, recommendation_type="smart_pricing", message=message, suggested_delta_percent=delta, confidence=max(55, score), metadata_json=factors)
        db.add(rec)
        created.append(rec)
    db.commit()
    for item in created:
        db.refresh(item)
    return created


@router.post("/admin/availability-conflicts/scan", response_model=list[AvailabilityConflictRead])
def scan_availability_conflicts(db: Session = Depends(get_db), current_user: User = Depends(require_role(*ADMIN_ROLES))) -> list[AvailabilityConflict]:
    created = []
    cars = db.query(Car).all()
    for car in cars:
        active_bookings = [booking for booking in car.bookings if booking.status in {BookingStatus.pending, BookingStatus.confirmed, BookingStatus.owner_ready, BookingStatus.active, BookingStatus.return_started, BookingStatus.late_return}]
        for idx, booking in enumerate(active_bookings):
            for other in active_bookings[idx + 1:]:
                if booking.start_date <= other.end_date and booking.end_date >= other.start_date:
                    conflict = AvailabilityConflict(car_id=car.id, booking_id=booking.id, conflict_type="double_booking", severity="high", description=f"Booking {booking.id} overlaps booking {other.id}")
                    db.add(conflict)
                    created.append(conflict)
        profile = db.query(VehicleOperationalProfile).filter(VehicleOperationalProfile.car_id == car.id).first()
        if car.is_active and profile and profile.status == VehicleStatus.maintenance:
            conflict = AvailabilityConflict(car_id=car.id, conflict_type="maintenance_bookable", severity="high", description="Vehicle is under maintenance but still visible")
            db.add(conflict)
            created.append(conflict)
        expired_doc = db.query(VerificationDocument).filter(VerificationDocument.car_id == car.id, VerificationDocument.status == DocumentStatus.expired).first()
        if car.is_active and expired_doc:
            conflict = AvailabilityConflict(car_id=car.id, conflict_type="expired_document_active", severity="high", description=f"Expired {expired_doc.kind.value} while vehicle is active")
            db.add(conflict)
            created.append(conflict)
        open_claim = db.query(DamageClaim).filter(DamageClaim.car_id == car.id, DamageClaim.status.in_([DamageClaimStatus.pending, DamageClaimStatus.under_review])).first()
        if car.is_active and open_claim:
            conflict = AvailabilityConflict(car_id=car.id, booking_id=open_claim.booking_id, conflict_type="open_damage_claim", severity="medium", description="Vehicle has unresolved damage claim")
            db.add(conflict)
            created.append(conflict)
    add_audit_log(db, current_user, "availability_conflicts.scanned", "availability_conflict", None, {"created": len(created)})
    db.commit()
    for conflict in created:
        db.refresh(conflict)
    return created


@router.get("/admin/availability-conflicts", response_model=list[AvailabilityConflictRead])
def list_availability_conflicts(db: Session = Depends(get_db), _: User = Depends(require_role(*ADMIN_ROLES))) -> list[AvailabilityConflict]:
    return db.query(AvailabilityConflict).order_by(AvailabilityConflict.created_at.desc()).limit(250).all()


@router.get("/bookings/{booking_id}/timeline", response_model=list[BookingTimelineEventRead])
def booking_timeline(booking_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> list[BookingTimelineEvent]:
    booking = db.get(Booking, booking_id)
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    assert_booking_participant_or_admin(current_user, booking)
    events = db.query(BookingTimelineEvent).filter(BookingTimelineEvent.booking_id == booking_id).order_by(BookingTimelineEvent.created_at.asc()).all()
    if events:
        return events
    add_timeline_event(db, booking, "booking.created", "Booking created", booking.renter)
    if booking.payment and booking.payment.status == PaymentStatus.paid:
        add_timeline_event(db, booking, "payment.succeeded", "Payment completed", booking.renter)
    if booking.rental_contract and booking.rental_contract.status == RentalContractStatus.signed:
        add_timeline_event(db, booking, "contract.signed", "Contract signed", booking.renter)
    for inspection in booking.inspections:
        add_timeline_event(db, booking, f"{inspection.inspection_type.value}.inspection", f"{inspection.inspection_type.value.title()} inspection completed", db.get(User, inspection.performed_by))
    if booking.review:
        add_timeline_event(db, booking, "review.submitted", "Review submitted", booking.renter)
    if booking.security_deposit and booking.security_deposit.status == DepositStatus.released:
        add_timeline_event(db, booking, "deposit.released", "Deposit released", booking.renter)
    db.commit()
    return db.query(BookingTimelineEvent).filter(BookingTimelineEvent.booking_id == booking_id).order_by(BookingTimelineEvent.created_at.asc()).all()


@router.get("/admin/activity-heatmap", response_model=ActivityHeatmap)
def admin_activity_heatmap(db: Session = Depends(get_db), _: User = Depends(require_role(*ADMIN_ROLES))) -> ActivityHeatmap:
    booked_rows = db.query(Car.location_city, func.count(Booking.id)).join(Booking, Booking.car_id == Car.id).group_by(Car.location_city).all()
    cancel_rows = db.query(Car.location_city, func.count(Booking.id)).join(Booking, Booking.car_id == Car.id).filter(Booking.status == BookingStatus.cancelled).group_by(Car.location_city).all()
    supply_rows = db.query(Car.location_city, func.count(Car.id)).group_by(Car.location_city).all()
    fraud_rows = db.query(Car.location_city, func.count(FraudSignal.id)).join(Booking, FraudSignal.booking_id == Booking.id).join(Car, Booking.car_id == Car.id).group_by(Car.location_city).all()
    demand_rows = db.query(SeasonalDemandSignal.city, func.max(SeasonalDemandSignal.demand_index)).group_by(SeasonalDemandSignal.city).all()
    return ActivityHeatmap(
        searched_cities={city: count * 3 for city, count in supply_rows},
        booked_cities={city: count for city, count in booked_rows},
        high_cancellation_cities={city: count for city, count in cancel_rows},
        high_fraud_risk_cities={city: count for city, count in fraud_rows},
        low_supply_cities={city: count for city, count in supply_rows if count < 3},
        high_demand_cities={city: int(index or 0) for city, index in demand_rows},
    )


@router.get("/owner/quality-metrics", response_model=OwnerQualityMetricRead)
def owner_quality_metrics(db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.owner))) -> OwnerQualityMetric:
    metric = owner_quality_for(db, current_user.id)
    db.commit()
    db.refresh(metric)
    return metric


@router.get("/renters/me/trust-badge", response_model=RenterTrustBadgeRead)
def my_renter_trust_badge(db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.renter))) -> RenterTrustBadge:
    badge = renter_trust_for(db, current_user.id)
    db.commit()
    db.refresh(badge)
    return badge


@router.post("/marketplace/search-alerts", response_model=SearchAlertRead, status_code=status.HTTP_201_CREATED)
def create_search_alert(payload: SearchAlertCreate, db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.renter))) -> SearchAlert:
    alert = SearchAlert(user_id=current_user.id, **payload.model_dump())
    db.add(alert)
    db.commit()
    db.refresh(alert)
    return alert


@router.get("/marketplace/search-alerts", response_model=list[SearchAlertRead])
def search_alerts(db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.renter))) -> list[SearchAlert]:
    return db.query(SearchAlert).filter(SearchAlert.user_id == current_user.id).order_by(SearchAlert.created_at.desc()).all()


@router.get("/owners/{owner_id}/public-profile", response_model=OwnerPublicProfileRead)
def owner_public_profile(owner_id: int, db: Session = Depends(get_db)) -> OwnerPublicProfileRead:
    owner = db.get(User, owner_id)
    if not owner or owner.role != UserRole.owner:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Owner not found")
    cars = db.query(Car).filter(Car.owner_id == owner_id, Car.is_active.is_(True)).all()
    car_ids = [car.id for car in cars]
    reviews = db.query(Review).filter(Review.car_id.in_(car_ids)).order_by(Review.created_at.desc()).limit(8).all() if car_ids else []
    rating = round(sum(review.rating for review in reviews) / len(reviews), 2) if reviews else None
    metric = owner_quality_for(db, owner_id)
    profile = ensure_owner_verification_profile(db, owner_id)
    db.commit()
    return OwnerPublicProfileRead(
        owner=UserRead.model_validate(owner),
        cars=[serialize_car(car) for car in cars],
        rating=rating,
        completed_rentals=metric.completed_trips,
        response_time_minutes=metric.average_response_time_minutes,
        verification_badge=profile.level.value,
        cancellation_rate=metric.cancellation_rate,
        joined_date=owner.created_at,
        reviews=[ReviewRead.model_validate(review).model_copy(update={"reviewer_name": review.reviewer.full_name if review.reviewer else None}) for review in reviews],
    )


@router.get("/marketplace/ranked-cars", response_model=list[CarRankingExplanation])
def ranked_cars(db: Session = Depends(get_db)) -> list[CarRankingExplanation]:
    items = []
    for car in db.query(Car).filter(Car.is_active.is_(True)).all():
        score, factors = rank_car(db, car)
        items.append(CarRankingExplanation(car=serialize_car(car), score=score, factors=factors))
    return sorted(items, key=lambda item: item.score, reverse=True)[:50]


@router.post("/admin/reason-codes", response_model=ReasonCodeRead, status_code=status.HTTP_201_CREATED)
def create_reason_code(payload: ReasonCodeCreate, db: Session = Depends(get_db), current_user: User = Depends(require_role(*ADMIN_ROLES))) -> ReasonCode:
    code = ReasonCode(**payload.model_dump(), code=payload.code.lower())
    db.add(code)
    add_audit_log(db, current_user, "reason_code.created", "reason_code", payload.code, payload.model_dump())
    db.commit()
    db.refresh(code)
    return code


@router.get("/admin/reason-codes", response_model=list[ReasonCodeRead])
def reason_codes(db: Session = Depends(get_db), _: User = Depends(require_role(*ADMIN_ROLES))) -> list[ReasonCode]:
    return db.query(ReasonCode).order_by(ReasonCode.category.asc(), ReasonCode.code.asc()).all()


@router.post("/admin/export-reports", response_model=ExportReportRead, status_code=status.HTTP_201_CREATED)
def create_export_report(payload: ExportReportCreate, db: Session = Depends(get_db), current_user: User = Depends(require_role(*ADMIN_ROLES))) -> ExportReport:
    report = ExportReport(
        report_type=payload.report_type,
        format=payload.format,
        status=ExportReportStatus.ready,
        requested_by=current_user.id,
        params_json=payload.params_json,
        file_url=f"/uploads/reports/{payload.report_type}-{int(datetime.utcnow().timestamp())}.{payload.format.value}",
        completed_at=datetime.utcnow(),
    )
    db.add(report)
    add_audit_log(db, current_user, "export_report.created", "export_report", None, payload.model_dump())
    db.commit()
    db.refresh(report)
    return report


@router.get("/admin/export-reports", response_model=list[ExportReportRead])
def export_reports(db: Session = Depends(get_db), _: User = Depends(require_role(*ADMIN_ROLES))) -> list[ExportReport]:
    return db.query(ExportReport).order_by(ExportReport.created_at.desc()).limit(100).all()


@router.post("/admin/webhooks", response_model=WebhookEndpointRead, status_code=status.HTTP_201_CREATED)
def create_webhook_endpoint(payload: WebhookEndpointCreate, db: Session = Depends(get_db), current_user: User = Depends(require_role(*ADMIN_ROLES))) -> WebhookEndpoint:
    endpoint = WebhookEndpoint(**payload.model_dump(), created_by=current_user.id)
    db.add(endpoint)
    add_audit_log(db, current_user, "webhook_endpoint.created", "webhook_endpoint", None, payload.model_dump())
    db.commit()
    db.refresh(endpoint)
    return endpoint


@router.get("/admin/webhooks", response_model=list[WebhookEndpointRead])
def webhook_endpoints(db: Session = Depends(get_db), _: User = Depends(require_role(*ADMIN_ROLES))) -> list[WebhookEndpoint]:
    return db.query(WebhookEndpoint).order_by(WebhookEndpoint.created_at.desc()).all()


@router.post("/admin/webhooks/{endpoint_id}/test", response_model=WebhookDeliveryRead, status_code=status.HTTP_201_CREATED)
def test_webhook(endpoint_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_role(*ADMIN_ROLES))) -> WebhookDelivery:
    endpoint = db.get(WebhookEndpoint, endpoint_id)
    if not endpoint:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Webhook endpoint not found")
    delivery = WebhookDelivery(endpoint_id=endpoint.id, event_type="booking.created", payload_json={"test": True, "event": "booking.created"}, status=WebhookDeliveryStatus.pending)
    db.add(delivery)
    add_audit_log(db, current_user, "webhook_delivery.test_created", "webhook_endpoint", endpoint.id, {"event_type": delivery.event_type})
    db.commit()
    db.refresh(delivery)
    return delivery


@router.get("/admin/webhook-deliveries", response_model=list[WebhookDeliveryRead])
def webhook_deliveries(db: Session = Depends(get_db), _: User = Depends(require_role(*ADMIN_ROLES))) -> list[WebhookDelivery]:
    return db.query(WebhookDelivery).order_by(WebhookDelivery.created_at.desc()).limit(250).all()


@router.post("/mobile/devices", response_model=MobileDeviceRead, status_code=status.HTTP_201_CREATED)
def register_mobile_device(payload: MobileDeviceCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> MobileDevice:
    device = db.query(MobileDevice).filter(MobileDevice.user_id == current_user.id, MobileDevice.device_token == payload.device_token).first()
    if device:
        for key, value in payload.model_dump().items():
            setattr(device, key, value)
        device.last_seen_at = datetime.utcnow()
    else:
        device = MobileDevice(user_id=current_user.id, **payload.model_dump())
        db.add(device)
    db.commit()
    db.refresh(device)
    return device


@router.get("/mobile/devices", response_model=list[MobileDeviceRead])
def mobile_devices(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> list[MobileDevice]:
    return db.query(MobileDevice).filter(MobileDevice.user_id == current_user.id).order_by(MobileDevice.last_seen_at.desc()).all()


@router.post("/mobile/sessions", response_model=MobileSessionRead, status_code=status.HTTP_201_CREATED)
def create_mobile_session(device_id: int | None = None, app_version: str | None = None, api_version: str = "v1", db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> MobileSession:
    session = MobileSession(user_id=current_user.id, device_id=device_id, app_version=app_version, api_version=api_version)
    db.add(session)
    db.commit()
    db.refresh(session)
    return session



@router.post("/bookings/{booking_id}/handover-qr", response_model=BookingHandoverQrRead, status_code=status.HTTP_201_CREATED)
def create_handover_qr(
    booking_id: int,
    payload: BookingHandoverQrCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.owner, *ADMIN_ROLES)),
) -> BookingHandoverQr:
    booking = db.get(Booking, booking_id)
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    assert_booking_participant_or_admin(current_user, booking)
    contract = ensure_contract(db, booking)
    db.flush()
    token = secrets.token_urlsafe(24)
    item = BookingHandoverQr(
        booking_id=booking.id,
        token=token,
        generated_by=current_user.id,
        contract_id=contract.id,
        expires_at=payload.expires_at or datetime.utcnow() + timedelta(hours=2),
        qr_payload={"booking_id": booking.id, "token": token, "contract_id": contract.id, "inspection_required": True},
    )
    db.add(item)
    add_timeline_event(db, booking, "handover.qr_generated", "Pickup QR generated", current_user, {"token": token})
    add_audit_log(db, current_user, "handover_qr.generated", "booking", booking.id, {"expires_at": item.expires_at.isoformat() if item.expires_at else None})
    db.commit()
    db.refresh(item)
    return item


@router.post("/bookings/handover-qr/scan", response_model=BookingHandoverQrRead)
def scan_handover_qr(payload: HandoverQrScan, db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.renter))) -> BookingHandoverQr:
    item = db.query(BookingHandoverQr).filter(BookingHandoverQr.token == payload.token).first()
    if not item or item.status != HandoverQrStatus.generated:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Handover QR not found")
    if item.expires_at and item.expires_at < datetime.utcnow():
        item.status = HandoverQrStatus.expired
        db.commit()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Handover QR expired")
    booking = db.get(Booking, item.booking_id)
    if not booking or booking.renter_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="QR belongs to another renter")
    item.status = HandoverQrStatus.scanned
    item.scanned_by = current_user.id
    item.scanned_at = datetime.utcnow()
    booking.status = BookingStatus.pickup_started
    add_timeline_event(db, booking, "handover.qr_scanned", "Renter scanned pickup QR", current_user, {"qr_id": item.id})
    db.commit()
    db.refresh(item)
    return item


@router.post("/bookings/{booking_id}/contract-versions", response_model=RentalContractVersionRead, status_code=status.HTTP_201_CREATED)
def create_contract_version(
    booking_id: int,
    payload: RentalContractVersionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> RentalContractVersion:
    booking = db.get(Booking, booking_id)
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    assert_booking_participant_or_admin(current_user, booking)
    contract = ensure_contract(db, booking)
    db.flush()
    latest = db.query(func.max(RentalContractVersion.version_number)).filter(RentalContractVersion.contract_id == contract.id).scalar() or 0
    db.query(RentalContractVersion).filter(RentalContractVersion.contract_id == contract.id, RentalContractVersion.status == ContractVersionStatus.active).update({"status": ContractVersionStatus.superseded})
    item = RentalContractVersion(
        contract_id=contract.id,
        booking_id=booking.id,
        version_number=latest + 1,
        status=ContractVersionStatus.active,
        pdf_url=f"/uploads/contracts/booking-{booking.id}-v{latest + 1}.pdf",
        content_json=payload.content_json or build_contract_snapshot(booking),
        ip_address=payload.ip_address,
        created_by=current_user.id,
    )
    db.add(item)
    add_timeline_event(db, booking, "contract.version_created", f"Contract version {latest + 1} created", current_user)
    db.commit()
    db.refresh(item)
    return item


@router.get("/contracts/{contract_id}/versions", response_model=list[RentalContractVersionRead])
def contract_versions(contract_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> list[RentalContractVersion]:
    contract = db.get(RentalContract, contract_id)
    if not contract:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Contract not found")
    assert_booking_participant_or_admin(current_user, contract.booking)
    return db.query(RentalContractVersion).filter(RentalContractVersion.contract_id == contract_id).order_by(RentalContractVersion.version_number.asc()).all()


@router.post("/owner/vehicles/{car_id}/identity-check", response_model=VehicleIdentityCheckRead, status_code=status.HTTP_201_CREATED)
def run_vehicle_identity_check(car_id: int, payload: VehicleIdentityCheckCreate, db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.owner, *ADMIN_ROLES))) -> VehicleIdentityCheck:
    car = assert_car_owner_or_admin(db, car_id, current_user)
    profile = db.query(VehicleOperationalProfile).filter(VehicleOperationalProfile.car_id == car.id).first()
    vin = payload.vin or (profile.vin if profile else None)
    plate = payload.license_plate or (profile.license_plate if profile else None)
    duplicate_vin_count = db.query(VehicleOperationalProfile).filter(VehicleOperationalProfile.car_id != car.id, VehicleOperationalProfile.vin == vin).count() if vin else 0
    duplicate_plate_count = db.query(VehicleOperationalProfile).filter(VehicleOperationalProfile.car_id != car.id, VehicleOperationalProfile.license_plate == plate).count() if plate else 0
    suspicious = bool(duplicate_vin_count or duplicate_plate_count)
    check = VehicleIdentityCheck(
        car_id=car.id,
        vin=vin,
        license_plate=plate,
        duplicate_vin_count=duplicate_vin_count,
        duplicate_plate_count=duplicate_plate_count,
        suspicious=suspicious,
        status=IdentityCheckStatus.suspicious if suspicious else IdentityCheckStatus.clear,
        admin_warning="Duplicate VIN or license plate detected" if suspicious else None,
    )
    db.add(check)
    if profile:
        if vin:
            profile.vin = vin
        if plate and plate != profile.license_plate:
            db.add(VehiclePlateHistory(car_id=car.id, old_license_plate=profile.license_plate, new_license_plate=plate, changed_by=current_user.id, reason="Identity check update"))
            profile.license_plate = plate
        if suspicious:
            profile.status = VehicleStatus.pending_approval
            db.add(ModerationQueueItem(queue_type="vehicle_identity", entity_type="car", entity_id=str(car.id), priority="high", summary="Duplicate VIN/license plate warning", metadata_json={"vin": vin, "license_plate": plate}))
    db.commit()
    db.refresh(check)
    return check


@router.get("/owner/vehicles/{car_id}/plate-history", response_model=list[VehiclePlateHistoryRead])
def vehicle_plate_history(car_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> list[VehiclePlateHistory]:
    assert_car_owner_or_admin(db, car_id, current_user)
    return db.query(VehiclePlateHistory).filter(VehiclePlateHistory.car_id == car_id).order_by(VehiclePlateHistory.created_at.desc()).all()


@router.post("/bookings/{booking_id}/cancellation-records", response_model=CancellationRecordRead, status_code=status.HTTP_201_CREATED)
def record_cancellation(booking_id: int, payload: CancellationRecordCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> CancellationRecord:
    booking = db.get(Booking, booking_id)
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    assert_booking_participant_or_admin(current_user, booking)
    if payload.actor_type == CancellationActorType.owner and current_user.id != booking.car.owner_id and current_user.role not in ADMIN_ROLES:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only owner/admin can record owner cancellation")
    if payload.actor_type == CancellationActorType.renter and current_user.id != booking.renter_id and current_user.role not in ADMIN_ROLES:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only renter/admin can record renter cancellation")
    days_before_start = (booking.start_date - date.today()).days
    refund = booking.total_cents if days_before_start >= 2 else int(booking.total_cents * 0.4) if days_before_start >= 0 else 0
    penalty = 0
    coupon_code = None
    owner_delta = 0
    renter_delta = 0
    if payload.actor_type == CancellationActorType.owner:
        penalty = max(10000, int(booking.total_cents * 0.15))
        coupon_code = f"OWNERCXL{booking.id}"
        owner_delta = -8
        metric = owner_quality_for(db, booking.car.owner_id)
        metric.cancellation_rate = min(100, metric.cancellation_rate + 3)
    elif payload.actor_type == CancellationActorType.renter:
        renter_delta = 8 if refund < booking.total_cents else 2
        profile = get_or_create_trust_profile(db, booking.renter_id)
        profile.risk_score = min(100, profile.risk_score + renter_delta)
    booking.status = BookingStatus.cancelled
    record = CancellationRecord(booking_id=booking.id, actor_id=current_user.id, actor_type=payload.actor_type, reason=payload.reason, refund_cents=refund, penalty_cents=penalty, compensation_coupon_code=coupon_code, owner_ranking_delta=owner_delta, renter_risk_delta=renter_delta)
    db.add(record)
    if coupon_code:
        db.add(Coupon(code=coupon_code, discount_type="fixed", discount_value=min(50000, penalty), max_redemptions=1))
    add_timeline_event(db, booking, "booking.cancelled", "Cancellation recorded", current_user, {"actor_type": payload.actor_type.value, "refund_cents": refund, "penalty_cents": penalty})
    db.commit()
    db.refresh(record)
    return record


@router.post("/bookings/{booking_id}/extensions", response_model=TripExtensionRequestRead, status_code=status.HTTP_201_CREATED)
def request_trip_extension(booking_id: int, payload: TripExtensionRequestCreate, db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.renter))) -> TripExtensionRequest:
    booking = db.get(Booking, booking_id)
    if not booking or booking.renter_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    if payload.requested_end_date <= booking.end_date:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Extension must move the end date later")
    extra_days = (payload.requested_end_date - booking.end_date).days
    extra_price = extra_days * booking.car.daily_rate_cents
    item = TripExtensionRequest(booking_id=booking.id, requested_by=current_user.id, requested_end_date=payload.requested_end_date, extra_days=extra_days, extra_price_cents=extra_price)
    db.add(item)
    db.add(Notification(user_id=booking.car.owner_id, channel=NotificationChannel.in_app, title="Trip extension requested", body=f"Booking #{booking.id} requested {extra_days} more day(s).", metadata_json={"booking_id": booking.id}))
    add_timeline_event(db, booking, "extension.requested", "Trip extension requested", current_user, {"extra_days": extra_days, "extra_price_cents": extra_price})
    db.commit()
    db.refresh(item)
    return item


@router.patch("/extensions/{extension_id}/decision", response_model=TripExtensionRequestRead)
def decide_trip_extension(extension_id: int, payload: TripExtensionDecision, db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.owner, *ADMIN_ROLES))) -> TripExtensionRequest:
    item = db.get(TripExtensionRequest, extension_id)
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Extension not found")
    booking = db.get(Booking, item.booking_id)
    assert_booking_participant_or_admin(current_user, booking)
    item.status = payload.status
    item.owner_decision_by = current_user.id
    item.decision_reason = payload.decision_reason
    item.decided_at = datetime.utcnow()
    if payload.status == TripExtensionStatus.accepted:
        booking.end_date = item.requested_end_date
        booking.total_cents += item.extra_price_cents
        version = RentalContractVersion(contract_id=ensure_contract(db, booking).id, booking_id=booking.id, version_number=(db.query(func.max(RentalContractVersion.version_number)).filter(RentalContractVersion.booking_id == booking.id).scalar() or 0) + 1, status=ContractVersionStatus.active, pdf_url=f"/uploads/contracts/booking-{booking.id}-extension.pdf", content_json=build_contract_snapshot(booking), created_by=current_user.id)
        db.add(version)
        db.flush()
        item.contract_version_id = version.id
    add_timeline_event(db, booking, "extension.decision", f"Trip extension {payload.status.value}", current_user)
    db.commit()
    db.refresh(item)
    return item


@router.get("/bookings/{booking_id}/extensions", response_model=list[TripExtensionRequestRead])
def booking_extensions(booking_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> list[TripExtensionRequest]:
    booking = db.get(Booking, booking_id)
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    assert_booking_participant_or_admin(current_user, booking)
    return db.query(TripExtensionRequest).filter(TripExtensionRequest.booking_id == booking_id).order_by(TripExtensionRequest.created_at.desc()).all()


@router.post("/bookings/{booking_id}/emergency", response_model=EmergencyCaseRead, status_code=status.HTTP_201_CREATED)
def create_emergency_case(booking_id: int, payload: EmergencyCaseCreate, db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.renter))) -> EmergencyCase:
    booking = db.get(Booking, booking_id)
    if not booking or booking.renter_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    instructions = "Move to a safe place, contact local emergency services if needed, keep photos/documents, and wait for owner/admin follow-up."
    ticket = SupportTicket(user_id=current_user.id, subject=f"Emergency: {payload.emergency_type.value}", category="emergency", priority="high", description=payload.notes or instructions, status=TicketStatus.escalated)
    db.add(ticket)
    db.flush()
    case = EmergencyCase(booking_id=booking.id, renter_id=current_user.id, emergency_type=payload.emergency_type, status=EmergencyStatus.admin_notified, latitude=payload.latitude, longitude=payload.longitude, instructions=instructions, support_ticket_id=ticket.id, metadata_json={"notes": payload.notes})
    db.add(case)
    db.add(Notification(user_id=booking.car.owner_id, channel=NotificationChannel.push, title="Trip emergency", body=f"Emergency opened for booking #{booking.id}.", metadata_json={"booking_id": booking.id}))
    for admin in db.query(User).filter(User.role.in_(ADMIN_ROLES)).all():
        db.add(Notification(user_id=admin.id, channel=NotificationChannel.in_app, title="Emergency case opened", body=f"Booking #{booking.id}: {payload.emergency_type.value}", metadata_json={"booking_id": booking.id}))
    add_timeline_event(db, booking, "emergency.opened", "Emergency case opened", current_user, {"type": payload.emergency_type.value})
    db.commit()
    db.refresh(case)
    return case


@router.post("/bookings/{booking_id}/lost-items", response_model=LostItemReportRead, status_code=status.HTTP_201_CREATED)
def create_lost_item_report(booking_id: int, payload: LostItemReportCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> LostItemReport:
    booking = db.get(Booking, booking_id)
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    assert_booking_participant_or_admin(current_user, booking)
    item = LostItemReport(booking_id=booking.id, reported_by=current_user.id, owner_id=booking.car.owner_id, renter_id=booking.renter_id, item_name=payload.item_name, description=payload.description, status=payload.status, delivery_fee_cents=payload.delivery_fee_cents)
    db.add(item)
    db.add(ModerationQueueItem(queue_type="lost_items", entity_type="lost_item_report", priority="normal", summary=f"Lost/found item for booking #{booking.id}: {payload.item_name}", metadata_json={"booking_id": booking.id}))
    db.commit()
    db.refresh(item)
    return item


@router.get("/lost-items", response_model=list[LostItemReportRead])
def lost_item_reports(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> list[LostItemReport]:
    query = db.query(LostItemReport).order_by(LostItemReport.created_at.desc())
    if current_user.role == UserRole.owner:
        query = query.filter(LostItemReport.owner_id == current_user.id)
    elif current_user.role == UserRole.renter:
        query = query.filter(LostItemReport.renter_id == current_user.id)
    elif current_user.role not in ADMIN_ROLES:
        query = query.filter(False)
    return query.limit(250).all()


@router.post("/bookings/{booking_id}/replacement-offers", response_model=VehicleReplacementOfferRead, status_code=status.HTTP_201_CREATED)
def propose_replacement(booking_id: int, payload: VehicleReplacementOfferCreate, db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.owner, *ADMIN_ROLES))) -> VehicleReplacementOffer:
    booking = db.get(Booking, booking_id)
    replacement = db.get(Car, payload.replacement_car_id)
    if not booking or not replacement:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking or replacement car not found")
    assert_booking_participant_or_admin(current_user, booking)
    if current_user.role == UserRole.owner and replacement.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Replacement must belong to the owner")
    days = (booking.end_date - booking.start_date).days + 1
    price_diff = days * replacement.daily_rate_cents - booking.base_total_cents
    offer = VehicleReplacementOffer(booking_id=booking.id, original_car_id=booking.car_id, replacement_car_id=replacement.id, proposed_by=current_user.id, price_difference_cents=price_diff, refund_cents=max(0, -price_diff), admin_forced=payload.admin_forced and current_user.role in ADMIN_ROLES, status=ReplacementOfferStatus.forced_by_admin if payload.admin_forced and current_user.role in ADMIN_ROLES else ReplacementOfferStatus.proposed)
    db.add(offer)
    db.add(Notification(user_id=booking.renter_id, channel=NotificationChannel.in_app, title="Replacement car offered", body=f"A replacement was proposed for booking #{booking.id}.", metadata_json={"booking_id": booking.id, "replacement_car_id": replacement.id}))
    db.commit()
    db.refresh(offer)
    return offer


@router.patch("/replacement-offers/{offer_id}/decision", response_model=VehicleReplacementOfferRead)
def decide_replacement_offer(offer_id: int, payload: VehicleReplacementDecision, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> VehicleReplacementOffer:
    offer = db.get(VehicleReplacementOffer, offer_id)
    if not offer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Replacement offer not found")
    booking = db.get(Booking, offer.booking_id)
    if current_user.role not in ADMIN_ROLES and current_user.id != booking.renter_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only renter/admin can decide replacement")
    offer.status = payload.status
    offer.renter_decision_by = current_user.id
    offer.decided_at = datetime.utcnow()
    if payload.status in {ReplacementOfferStatus.accepted, ReplacementOfferStatus.forced_by_admin}:
        booking.car_id = offer.replacement_car_id
        booking.total_cents += max(0, offer.price_difference_cents)
    elif payload.status == ReplacementOfferStatus.rejected:
        offer.refund_cents = booking.total_cents
    db.commit()
    db.refresh(offer)
    return offer


@router.get("/vehicles/{car_id}/similar", response_model=SimilarCarsResponse)
def similar_cars(car_id: int, start_date: date | None = None, end_date: date | None = None, db: Session = Depends(get_db)) -> SimilarCarsResponse:
    car = db.get(Car, car_id)
    if not car:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Car not found")
    min_price = int(car.daily_rate_cents * 0.75)
    max_price = int(car.daily_rate_cents * 1.35)
    query = db.query(Car).filter(Car.id != car.id, Car.is_active.is_(True), Car.location_city == car.location_city, Car.daily_rate_cents.between(min_price, max_price))
    if car.category:
        query = query.filter(Car.category == car.category)
    if start_date and end_date:
        query = query.filter(Car.availability_start <= start_date, Car.availability_end >= end_date)
    alternatives = sorted(query.limit(12).all(), key=lambda item: (item.transmission != car.transmission, abs(item.seats - car.seats), abs(item.daily_rate_cents - car.daily_rate_cents)))
    return SimilarCarsResponse(unavailable_car_id=car.id, alternatives=[serialize_car(item) for item in alternatives[:8]])


@router.post("/reviews/{review_id}/report", response_model=ReviewReportRead, status_code=status.HTTP_201_CREATED)
def report_review(review_id: int, payload: ReviewReportCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> ReviewReport:
    review = db.get(Review, review_id)
    if not review:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Review not found")
    review.reported_count += 1
    review.moderation_status = "reported"
    report = ReviewReport(review_id=review.id, reported_by=current_user.id, reason=payload.reason)
    db.add(report)
    db.add(ModerationQueueItem(queue_type="reported_reviews", entity_type="review", entity_id=str(review.id), priority="normal", summary=f"Review reported: {payload.reason}", metadata_json={"reported_count": review.reported_count}))
    db.commit()
    db.refresh(report)
    return report


@router.get("/bookings/{booking_id}/price-breakdown", response_model=PriceTransparencySnapshotRead)
def booking_price_breakdown(booking_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> PriceTransparencySnapshot:
    booking = db.get(Booking, booking_id)
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    assert_booking_participant_or_admin(current_user, booking)
    item = db.query(PriceTransparencySnapshot).filter(PriceTransparencySnapshot.booking_id == booking_id).first()
    if not item:
        days = (booking.end_date - booking.start_date).days + 1
        item = PriceTransparencySnapshot(booking_id=booking.id, daily_rate_cents=booking.car.daily_rate_cents, days=days, insurance_cents=booking.insurance_total_cents, delivery_fee_cents=booking.delivery_fee_cents, deposit_cents=booking.deposit_cents, total_pay_now_cents=booking.total_cents)
        db.add(item)
        db.commit()
        db.refresh(item)
    return item


@router.post("/owner/vehicles/{car_id}/calendar-sync", response_model=VehicleCalendarSyncRead, status_code=status.HTTP_201_CREATED)
def create_calendar_sync(car_id: int, payload: VehicleCalendarSyncCreate, db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.owner, *ADMIN_ROLES))) -> VehicleCalendarSync:
    car = assert_car_owner_or_admin(db, car_id, current_user)
    item = VehicleCalendarSync(car_id=car.id, owner_id=car.owner_id, provider=payload.provider, external_calendar_url=payload.external_calendar_url, export_url=f"/api/enterprise/owner/vehicles/{car.id}/calendar.ics", last_synced_at=datetime.utcnow())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.get("/owner/vehicles/{car_id}/calendar-sync", response_model=list[VehicleCalendarSyncRead])
def vehicle_calendar_syncs(car_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.owner, *ADMIN_ROLES))) -> list[VehicleCalendarSync]:
    assert_car_owner_or_admin(db, car_id, current_user)
    return db.query(VehicleCalendarSync).filter(VehicleCalendarSync.car_id == car_id).order_by(VehicleCalendarSync.created_at.desc()).all()


@router.post("/owner/vehicles/{car_id}/calendar-sync/import-blocks", response_model=list[AvailabilityBlockRead])
def import_calendar_blocks(car_id: int, start_date: date, end_date: date, reason: str = "external_calendar", db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.owner, *ADMIN_ROLES))):
    car = assert_car_owner_or_admin(db, car_id, current_user)
    block = AvailabilityBlock(car_id=car.id, start_date=start_date, end_date=end_date, reason=reason, created_by=current_user.id)
    db.add(block)
    db.commit()
    db.refresh(block)
    return [block]


@router.get("/owner/vehicles/{car_id}/checklist", response_model=list[OwnerChecklistItemRead])
def owner_assistant_checklist(car_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.owner, *ADMIN_ROLES))) -> list[OwnerChecklistItem]:
    car = assert_car_owner_or_admin(db, car_id, current_user)
    existing = db.query(OwnerChecklistItem).filter(OwnerChecklistItem.car_id == car.id).all()
    if not existing:
        profile = db.query(VehicleOperationalProfile).filter(VehicleOperationalProfile.car_id == car.id).first()
        photo_count = len((profile.media or {}).get("images", [])) if profile and profile.media else (1 if car.image_url else 0)
        checks = [
            ("photos", "Upload at least 6 photos", photo_count >= 6),
            ("insurance", "Add insurance document", bool(db.query(VerificationDocument).filter(VerificationDocument.car_id == car.id, VerificationDocument.kind == DocumentKind.insurance).first())),
            ("registration", "Add registration document", bool(db.query(VerificationDocument).filter(VerificationDocument.car_id == car.id, VerificationDocument.kind == DocumentKind.car_registration).first())),
            ("availability", "Set availability", bool(car.availability_start and car.availability_end)),
            ("pickup_location", "Set pickup location", bool(car.pickup_address)),
            ("pricing", "Add pricing", car.daily_rate_cents > 0),
            ("cancellation_policy", "Add cancellation policy", bool(profile and profile.cancellation_policy)),
            ("approval", "Submit for approval", bool(profile and profile.status != VehicleStatus.draft)),
        ]
        for key, label, completed in checks:
            db.add(OwnerChecklistItem(car_id=car.id, owner_id=car.owner_id, key=key, label=label, completed=completed, completed_at=datetime.utcnow() if completed else None))
        db.commit()
    return db.query(OwnerChecklistItem).filter(OwnerChecklistItem.car_id == car.id).all()


@router.get("/admin/vehicles/{car_id}/quality-score", response_model=VehicleQualityScoreRead)
def vehicle_quality_score(car_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_role(*ADMIN_ROLES))) -> VehicleQualityScore:
    car = db.get(Car, car_id)
    if not car:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Car not found")
    profile = db.query(VehicleOperationalProfile).filter(VehicleOperationalProfile.car_id == car.id).first()
    photo_count = len((profile.media or {}).get("images", [])) if profile and profile.media else (1 if car.image_url else 0)
    docs = db.query(VerificationDocument).filter(VerificationDocument.car_id == car.id, VerificationDocument.status.in_([DocumentStatus.valid, DocumentStatus.approved])).count()
    owner_metric = owner_quality_for(db, car.owner_id)
    completed = db.query(Booking).filter(Booking.car_id == car.id, Booking.status == BookingStatus.completed).count()
    photo_score = min(100, photo_count * 15)
    description_score = min(100, len(car.description or "") // 8)
    document_score = min(100, docs * 34)
    owner_score = max(0, min(100, int(owner_metric.acceptance_rate - owner_metric.cancellation_rate)))
    price_score = max(0, 100 - int(car.daily_rate_cents / 200))
    cancellation_score = max(0, 100 - int(owner_metric.cancellation_rate * 5))
    completed_trip_score = min(100, completed * 12)
    score = int((photo_score + description_score + document_score + owner_score + price_score + cancellation_score + completed_trip_score) / 7)
    item = db.query(VehicleQualityScore).filter(VehicleQualityScore.car_id == car.id).first()
    if not item:
        item = VehicleQualityScore(car_id=car.id)
        db.add(item)
    item.score = score
    item.photo_score = photo_score
    item.description_score = description_score
    item.document_score = document_score
    item.owner_score = owner_score
    item.price_score = price_score
    item.cancellation_score = cancellation_score
    item.completed_trip_score = completed_trip_score
    db.commit()
    db.refresh(item)
    return item


@router.post("/admin/eligibility-rules", response_model=VehicleEligibilityRuleRead, status_code=status.HTTP_201_CREATED)
def create_eligibility_rule(payload: VehicleEligibilityRuleCreate, db: Session = Depends(get_db), current_user: User = Depends(require_role(*ADMIN_ROLES))) -> VehicleEligibilityRule:
    item = VehicleEligibilityRule(**payload.model_dump())
    db.add(item)
    add_audit_log(db, current_user, "eligibility_rule.created", "vehicle_eligibility_rule", None, payload.model_dump())
    db.commit()
    db.refresh(item)
    return item


@router.get("/admin/eligibility-rules", response_model=list[VehicleEligibilityRuleRead])
def eligibility_rules(db: Session = Depends(get_db), _: User = Depends(require_role(*ADMIN_ROLES))) -> list[VehicleEligibilityRule]:
    return db.query(VehicleEligibilityRule).order_by(VehicleEligibilityRule.created_at.desc()).all()


@router.get("/vehicles/{car_id}/deposit-quote", response_model=DynamicDepositQuote)
def dynamic_deposit_quote(car_id: int, days: int = 1, db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.renter))) -> DynamicDepositQuote:
    car = db.get(Car, car_id)
    if not car:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Car not found")
    risk = get_or_create_trust_profile(db, current_user.id).risk_score
    amount = max(car.daily_rate_cents * 3, 250000)
    if risk >= 55:
        amount = int(amount * 1.35)
    if days > 3:
        amount += int((days - 3) * car.daily_rate_cents * 0.35)
    if car.daily_rate_cents >= 12000:
        amount = int(amount * 1.25)
    return DynamicDepositQuote(car_id=car.id, renter_id=current_user.id, amount_cents=amount, factors={"risk_score": risk, "days": days, "daily_rate_cents": car.daily_rate_cents, "category": car.category})


@router.get("/owner/payouts", response_model=list[OwnerPayoutRead])
def owner_payouts(db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.owner, *ADMIN_ROLES))) -> list[OwnerPayout]:
    query = db.query(OwnerPayout).order_by(OwnerPayout.created_at.desc())
    if current_user.role == UserRole.owner:
        query = query.filter(OwnerPayout.owner_id == current_user.id)
    return query.limit(250).all()


@router.post("/admin/payouts/{booking_id}/schedule", response_model=OwnerPayoutRead, status_code=status.HTTP_201_CREATED)
def schedule_owner_payout(booking_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_role(*ADMIN_ROLES))) -> OwnerPayout:
    booking = db.get(Booking, booking_id)
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    open_problem = db.query(DamageClaim).filter(DamageClaim.booking_id == booking.id, DamageClaim.status.in_([DamageClaimStatus.pending, DamageClaimStatus.under_review])).first() or db.query(Dispute).filter(Dispute.booking_id == booking.id, Dispute.status.in_([DisputeStatus.open, DisputeStatus.under_review])).first()
    status_value = OwnerPayoutStatus.held if open_problem else OwnerPayoutStatus.pending
    item = OwnerPayout(booking_id=booking.id, owner_id=booking.car.owner_id, amount_cents=int(booking.total_cents * 0.88), currency=booking.car.currency, status=status_value, hold_reason="Open dispute or damage claim" if open_problem else None, scheduled_at=datetime.utcnow() + timedelta(hours=24))
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.patch("/admin/payouts/{payout_id}/approve", response_model=OwnerPayoutRead)
def approve_owner_payout(payout_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_role(*ADMIN_ROLES))) -> OwnerPayout:
    payout = db.get(OwnerPayout, payout_id)
    if not payout:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Payout not found")
    payout.status = OwnerPayoutStatus.approved
    payout.admin_approved_by = current_user.id
    db.commit()
    db.refresh(payout)
    return payout


@router.get("/admin/platform-health", response_model=PlatformHealthSnapshotRead)
def platform_health(db: Session = Depends(get_db), current_user: User = Depends(require_role(*ADMIN_ROLES))) -> PlatformHealthSnapshot:
    item = PlatformHealthSnapshot(api_status="ok", database_status="ok", payment_provider_status="configured" if db.query(Payment).count() >= 0 else "unknown", queue_worker_status="demo", email_sms_status="demo", failed_jobs=db.query(SecurityEvent).filter(SecurityEvent.severity.in_([SecurityEventSeverity.high, SecurityEventSeverity.critical])).count(), slow_endpoints=[], error_rate_percent=0.2, metadata_json={"checked_by": current_user.id})
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.post("/admin/feature-flags", response_model=FeatureFlagRead, status_code=status.HTTP_201_CREATED)
def create_feature_flag(payload: FeatureFlagCreate, db: Session = Depends(get_db), current_user: User = Depends(require_role(*ADMIN_ROLES))) -> FeatureFlag:
    item = db.query(FeatureFlag).filter(FeatureFlag.key == payload.key).first()
    if not item:
        item = FeatureFlag(key=payload.key, label=payload.label)
        db.add(item)
    item.label = payload.label
    item.status = payload.status
    item.rules_json = payload.rules_json
    item.updated_by = current_user.id
    db.commit()
    db.refresh(item)
    return item


@router.get("/admin/feature-flags", response_model=list[FeatureFlagRead])
def feature_flags(db: Session = Depends(get_db), _: User = Depends(require_role(*ADMIN_ROLES))) -> list[FeatureFlag]:
    return db.query(FeatureFlag).order_by(FeatureFlag.key.asc()).all()


@router.post("/legal/terms-acceptance", response_model=TermsAcceptanceRead, status_code=status.HTTP_201_CREATED)
def accept_terms(payload: TermsAcceptanceCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> TermsAcceptance:
    item = TermsAcceptance(user_id=current_user.id, terms_version=payload.terms_version)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.get("/legal/terms-acceptance", response_model=list[TermsAcceptanceRead])
def my_terms_acceptance(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> list[TermsAcceptance]:
    return db.query(TermsAcceptance).filter(TermsAcceptance.user_id == current_user.id).order_by(TermsAcceptance.accepted_at.desc()).all()


@router.post("/privacy/requests", response_model=PrivacyRequestRead, status_code=status.HTTP_201_CREATED)
def create_privacy_request(payload: PrivacyRequestCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> PrivacyRequest:
    export_url = f"/uploads/privacy/user-{current_user.id}-data.json" if payload.request_type == "download_my_data" else None
    item = PrivacyRequest(user_id=current_user.id, request_type=payload.request_type, notes=payload.notes, export_url=export_url, status=PrivacyRequestStatus.completed if export_url else PrivacyRequestStatus.requested, completed_at=datetime.utcnow() if export_url else None)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.get("/privacy/requests", response_model=list[PrivacyRequestRead])
def privacy_requests(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> list[PrivacyRequest]:
    query = db.query(PrivacyRequest).order_by(PrivacyRequest.created_at.desc())
    if current_user.role not in ADMIN_ROLES:
        query = query.filter(PrivacyRequest.user_id == current_user.id)
    return query.limit(250).all()


@router.get("/privacy/preferences", response_model=NotificationPreferenceRead)
def privacy_preferences(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> NotificationPreference:
    item = db.query(NotificationPreference).filter(NotificationPreference.user_id == current_user.id).first()
    if not item:
        item = NotificationPreference(user_id=current_user.id)
        db.add(item)
        db.commit()
        db.refresh(item)
    return item


@router.patch("/privacy/preferences", response_model=NotificationPreferenceRead)
def update_privacy_preferences(payload: NotificationPreferenceUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> NotificationPreference:
    item = db.query(NotificationPreference).filter(NotificationPreference.user_id == current_user.id).first()
    if not item:
        item = NotificationPreference(user_id=current_user.id)
        db.add(item)
    for key, value in payload.model_dump().items():
        setattr(item, key, value)
    db.commit()
    db.refresh(item)
    return item


@router.post("/admin/simulations", response_model=AdminSimulationRead, status_code=status.HTTP_201_CREATED)
def create_admin_simulation(payload: AdminSimulationCreate, db: Session = Depends(get_db), current_user: User = Depends(require_role(*ADMIN_ROLES))) -> AdminSimulation:
    paid = db.query(func.coalesce(func.sum(Payment.amount_cents), 0)).filter(Payment.status == PaymentStatus.paid).scalar() or 0
    commission_bps = int(payload.inputs_json.get("commission_bps", 1200))
    demand_delta = float(payload.inputs_json.get("demand_delta_percent", 0))
    added_cars = int(payload.inputs_json.get("added_cars", 0))
    projected_revenue = int(paid * (1 + demand_delta / 100) + added_cars * 25000)
    results = {"projected_revenue_cents": projected_revenue, "projected_commission_cents": int(projected_revenue * commission_bps / 10000), "demand_delta_percent": demand_delta, "added_cars": added_cars}
    item = AdminSimulation(created_by=current_user.id, scenario_name=payload.scenario_name, inputs_json=payload.inputs_json, results_json=results)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.get("/admin/simulations", response_model=list[AdminSimulationRead])
def admin_simulations(db: Session = Depends(get_db), _: User = Depends(require_role(*ADMIN_ROLES))) -> list[AdminSimulation]:
    return db.query(AdminSimulation).order_by(AdminSimulation.created_at.desc()).limit(100).all()


@router.post("/admin/seo-pages", response_model=SeoLandingPageRead, status_code=status.HTTP_201_CREATED)
def create_seo_page(payload: SeoLandingPageCreate, db: Session = Depends(get_db), current_user: User = Depends(require_role(*ADMIN_ROLES))) -> SeoLandingPage:
    item = SeoLandingPage(**payload.model_dump())
    db.add(item)
    add_audit_log(db, current_user, "seo_page.created", "seo_landing_page", payload.slug, payload.model_dump())
    db.commit()
    db.refresh(item)
    return item


@router.get("/seo-pages", response_model=list[SeoLandingPageRead])
def seo_pages(city: str | None = None, category: str | None = None, db: Session = Depends(get_db)) -> list[SeoLandingPage]:
    query = db.query(SeoLandingPage).filter(SeoLandingPage.active.is_(True)).order_by(SeoLandingPage.slug.asc())
    if city:
        query = query.filter(SeoLandingPage.city.ilike(f"%{city}%"))
    if category:
        query = query.filter(SeoLandingPage.category.ilike(f"%{category}%"))
    return query.limit(100).all()


@router.get("/cancellation-policies", response_model=list[CancellationPolicyRead])
def list_cancellation_policies(db: Session = Depends(get_db)) -> list[CancellationPolicy]:
    return db.query(CancellationPolicy).filter(CancellationPolicy.active.is_(True)).order_by(CancellationPolicy.id.asc()).all()


@router.get("/insurance-products", response_model=list[InsuranceProductRead])
def list_insurance_products(db: Session = Depends(get_db)) -> list[InsuranceProduct]:
    return db.query(InsuranceProduct).filter(InsuranceProduct.active.is_(True)).order_by(InsuranceProduct.daily_rate_cents.asc()).all()


@router.post("/admin/insurance-products", response_model=InsuranceProductRead, status_code=status.HTTP_201_CREATED)
def create_insurance_product(
    payload: InsuranceProductCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(*ADMIN_ROLES)),
) -> InsuranceProduct:
    product = InsuranceProduct(**payload.model_dump())
    db.add(product)
    add_audit_log(db, current_user, "insurance.product.created", "insurance_product", None, payload.model_dump())
    db.commit()
    db.refresh(product)
    return product


@router.get("/deposits", response_model=list[SecurityDepositRead])
def deposits(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> list[SecurityDeposit]:
    query = db.query(SecurityDeposit).order_by(SecurityDeposit.created_at.desc())
    if current_user.role == UserRole.renter:
        query = query.filter(SecurityDeposit.renter_id == current_user.id)
    elif current_user.role == UserRole.owner:
        query = query.join(Booking).join(Car).filter(Car.owner_id == current_user.id)
    elif current_user.role not in ADMIN_ROLES:
        query = query.filter(False)
    return query.limit(250).all()


@router.get("/deposits/{deposit_id}/transactions", response_model=list[DepositTransactionRead])
def deposit_transactions(deposit_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> list[DepositTransaction]:
    deposit = db.get(SecurityDeposit, deposit_id)
    if not deposit:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Deposit not found")
    assert_booking_participant_or_admin(current_user, deposit.booking)
    return db.query(DepositTransaction).filter(DepositTransaction.deposit_id == deposit_id).order_by(DepositTransaction.created_at.desc()).all()


@router.patch("/admin/deposits/{deposit_id}/decision", response_model=SecurityDepositRead)
def decide_deposit_charge(
    deposit_id: int,
    payload: DepositChargeDecision,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(*ADMIN_ROLES)),
) -> SecurityDeposit:
    deposit = db.get(SecurityDeposit, deposit_id)
    if not deposit:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Deposit not found")
    if payload.kind == DepositTransactionKind.release:
        deposit.status = DepositStatus.released
        deposit.released_cents = deposit.amount_cents - deposit.charged_cents
        deposit.released_at = datetime.utcnow()
        amount = deposit.released_cents
    else:
        amount = deposit.amount_cents if payload.kind == DepositTransactionKind.full_charge else payload.amount_cents
        amount = min(amount, deposit.amount_cents - deposit.charged_cents)
        deposit.charged_cents += amount
        deposit.status = DepositStatus.fully_charged if deposit.charged_cents >= deposit.amount_cents else DepositStatus.partially_charged
    deposit.admin_approved_by = current_user.id
    deposit.admin_approved_at = datetime.utcnow()
    deposit_transaction(db, deposit, payload.kind, amount, current_user, payload.memo)
    add_audit_log(db, current_user, "deposit.decision", "security_deposit", deposit_id, payload.model_dump())
    db.commit()
    db.refresh(deposit)
    return deposit


@router.post("/damage-claims", response_model=DamageClaimRead, status_code=status.HTTP_201_CREATED)
def create_damage_claim(payload: DamageClaimCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> DamageClaim:
    booking = db.get(Booking, payload.booking_id)
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    assert_booking_participant_or_admin(current_user, booking)
    if current_user.role not in ADMIN_ROLES and current_user.id != booking.car.owner_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only the owner can open a damage claim")
    claim = DamageClaim(
        booking_id=booking.id,
        car_id=booking.car_id,
        owner_id=booking.car.owner_id,
        renter_id=booking.renter_id,
        title=payload.title,
        description=payload.description,
        proof_urls=payload.proof_urls,
        estimated_repair_cents=payload.estimated_repair_cents,
    )
    db.add(claim)
    db.add(
        ModerationQueueItem(
            queue_type="damage_claims",
            entity_type="damage_claim",
            priority="high",
            summary=f"Damage claim opened for booking #{booking.id}",
            metadata_json={"booking_id": booking.id, "estimated_repair_cents": payload.estimated_repair_cents},
        )
    )
    db.add(Notification(user_id=booking.renter_id, channel=NotificationChannel.in_app, title="Damage claim opened", body=payload.title, metadata_json={"booking_id": booking.id}))
    add_audit_log(db, current_user, "damage_claim.created", "booking", booking.id, payload.model_dump())
    db.commit()
    db.refresh(claim)
    return claim


@router.get("/damage-claims", response_model=list[DamageClaimRead])
def list_damage_claims(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> list[DamageClaim]:
    query = db.query(DamageClaim).order_by(DamageClaim.created_at.desc())
    if current_user.role == UserRole.owner:
        query = query.filter(DamageClaim.owner_id == current_user.id)
    elif current_user.role == UserRole.renter:
        query = query.filter(DamageClaim.renter_id == current_user.id)
    elif current_user.role not in ADMIN_ROLES:
        query = query.filter(False)
    return query.limit(250).all()


@router.patch("/damage-claims/{claim_id}/respond", response_model=DamageClaimRead)
def respond_damage_claim(
    claim_id: int,
    payload: DamageClaimResponse,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.renter)),
) -> DamageClaim:
    claim = db.get(DamageClaim, claim_id)
    if not claim or claim.renter_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Damage claim not found")
    claim.renter_response = payload.renter_response
    claim.status = DamageClaimStatus.under_review
    db.add(Notification(user_id=claim.owner_id, channel=NotificationChannel.in_app, title="Renter responded to damage claim", body=claim.title, metadata_json={"claim_id": claim.id}))
    db.commit()
    db.refresh(claim)
    return claim


@router.patch("/admin/damage-claims/{claim_id}/decision", response_model=DamageClaimRead)
def decide_damage_claim(
    claim_id: int,
    payload: DamageClaimDecision,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(*ADMIN_ROLES)),
) -> DamageClaim:
    claim = db.get(DamageClaim, claim_id)
    if not claim:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Damage claim not found")
    claim.status = payload.status
    claim.approved_charge_cents = payload.approved_charge_cents if payload.status in {DamageClaimStatus.accepted, DamageClaimStatus.paid} else 0
    claim.admin_notes = payload.admin_notes
    if payload.status in {DamageClaimStatus.accepted, DamageClaimStatus.paid, DamageClaimStatus.rejected}:
        claim.resolved_at = datetime.utcnow()
    deposit = claim.booking.security_deposit
    if deposit and payload.status in {DamageClaimStatus.accepted, DamageClaimStatus.paid} and payload.approved_charge_cents:
        amount = min(payload.approved_charge_cents, deposit.amount_cents - deposit.charged_cents)
        claim.deposit_deduction_cents = amount
        deposit.charged_cents += amount
        deposit.status = DepositStatus.fully_charged if deposit.charged_cents >= deposit.amount_cents else DepositStatus.partially_charged
        deposit.admin_approved_by = current_user.id
        deposit.admin_approved_at = datetime.utcnow()
        deposit_transaction(db, deposit, DepositTransactionKind.partial_charge, amount, current_user, "Damage claim deposit deduction")
    add_audit_log(db, current_user, "damage_claim.decision", "damage_claim", claim_id, payload.model_dump())
    db.commit()
    db.refresh(claim)
    return claim


@router.get("/vehicles/{car_id}/damage-history", response_model=list[DamageClaimRead])
def vehicle_damage_history(car_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> list[DamageClaim]:
    car = assert_car_owner_or_admin(db, car_id, current_user)
    return db.query(DamageClaim).filter(DamageClaim.car_id == car.id).order_by(DamageClaim.created_at.desc()).all()


@router.patch("/contracts/{contract_id}/sign", response_model=RentalContractRead)
def sign_contract(
    contract_id: int,
    payload: ContractSignature,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> RentalContract:
    contract = db.get(RentalContract, contract_id)
    if not contract:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Contract not found")
    assert_booking_participant_or_admin(current_user, contract.booking)
    if current_user.id == contract.booking.renter_id and payload.renter_signature:
        contract.renter_signature = payload.renter_signature
    if current_user.id == contract.booking.car.owner_id and payload.owner_signature:
        contract.owner_signature = payload.owner_signature
    if contract.renter_signature and contract.owner_signature:
        contract.status = RentalContractStatus.signed
        contract.signed_at = datetime.utcnow()
    db.commit()
    db.refresh(contract)
    return contract


@router.post("/owner/maintenance", response_model=MaintenanceRecordRead, status_code=status.HTTP_201_CREATED)
def create_maintenance_record(
    payload: MaintenanceRecordCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.owner, *ADMIN_ROLES)),
) -> VehicleMaintenanceRecord:
    car = assert_car_owner_or_admin(db, payload.car_id, current_user)
    record = VehicleMaintenanceRecord(**payload.model_dump())
    db.add(record)
    if payload.makes_vehicle_unavailable and payload.status in {MaintenanceStatus.scheduled, MaintenanceStatus.in_progress}:
        car.is_active = False
        profile = db.query(VehicleOperationalProfile).filter(VehicleOperationalProfile.car_id == car.id).first()
        if profile:
            profile.status = VehicleStatus.maintenance
    add_audit_log(db, current_user, "maintenance.created", "car", car.id, payload.model_dump())
    db.commit()
    db.refresh(record)
    return record


@router.get("/owner/maintenance", response_model=list[MaintenanceRecordRead])
def maintenance_records(db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.owner, *ADMIN_ROLES))) -> list[VehicleMaintenanceRecord]:
    query = db.query(VehicleMaintenanceRecord).join(Car, VehicleMaintenanceRecord.car_id == Car.id).order_by(VehicleMaintenanceRecord.created_at.desc())
    if current_user.role == UserRole.owner:
        query = query.filter(Car.owner_id == current_user.id)
    return query.limit(250).all()


@router.get("/owner/advanced-analytics", response_model=OwnerAdvancedAnalytics)
def owner_advanced_analytics(db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.owner))) -> OwnerAdvancedAnalytics:
    cars = db.query(Car).filter(Car.owner_id == current_user.id).all()
    car_ids = [car.id for car in cars]
    bookings = db.query(Booking).filter(Booking.car_id.in_(car_ids)).all() if car_ids else []
    revenue_by_city: dict[str, int] = {}
    revenue_by_category: dict[str, int] = {}
    top_vehicles = []
    occupancy = []
    ratings_by_vehicle = []
    low_performance = []
    for car in cars:
        car_bookings = [booking for booking in bookings if booking.car_id == car.id]
        revenue = sum(booking.total_cents for booking in car_bookings if booking.status != BookingStatus.cancelled)
        revenue_by_city[car.location_city] = revenue_by_city.get(car.location_city, 0) + revenue
        revenue_by_category[car.category] = revenue_by_category.get(car.category, 0) + revenue
        reviews = car.reviews or []
        rating = round(sum(review.rating for review in reviews) / len(reviews), 2) if reviews else None
        top_vehicles.append({"car_id": car.id, "label": f"{car.make} {car.model}", "revenue_cents": revenue})
        occupancy_rate = min(100, round(len(car_bookings) / 30 * 100, 2))
        occupancy.append({"car_id": car.id, "label": f"{car.make} {car.model}", "occupancy_rate": occupancy_rate})
        ratings_by_vehicle.append({"car_id": car.id, "label": f"{car.make} {car.model}", "average_rating": rating})
        if revenue < car.daily_rate_cents * 2 or (rating is not None and rating < 4):
            low_performance.append({"car_id": car.id, "label": f"{car.make} {car.model}", "revenue_cents": revenue, "average_rating": rating})
    maintenance_cost = db.query(func.coalesce(func.sum(VehicleMaintenanceRecord.cost_cents), 0)).filter(VehicleMaintenanceRecord.car_id.in_(car_ids)).scalar() if car_ids else 0
    upcoming = [booking for booking in bookings if booking.start_date >= date.today() and booking.status in {BookingStatus.confirmed, BookingStatus.owner_ready}]
    expiring_docs = []
    if car_ids:
        docs = db.query(VerificationDocument).filter(VerificationDocument.car_id.in_(car_ids), VerificationDocument.expires_at.isnot(None)).all()
        for doc in docs:
            if doc.expires_at and doc.expires_at <= date.today() + timedelta(days=30):
                expiring_docs.append({"document_id": doc.id, "car_id": doc.car_id, "kind": doc.kind.value, "expires_at": doc.expires_at.isoformat(), "status": doc.status.value})
    monthly = [{"month": "current", "revenue_cents": sum(booking.total_cents for booking in bookings if booking.status != BookingStatus.cancelled)}]
    return OwnerAdvancedAnalytics(
        monthly_earnings=monthly,
        top_vehicles=sorted(top_vehicles, key=lambda item: item["revenue_cents"], reverse=True)[:5],
        occupancy_by_vehicle=occupancy,
        cancelled_booking_stats={"cancelled": sum(1 for booking in bookings if booking.status == BookingStatus.cancelled), "total": len(bookings)},
        average_rating_by_vehicle=ratings_by_vehicle,
        revenue_by_city=revenue_by_city,
        revenue_by_category=revenue_by_category,
        maintenance_cost_cents=int(maintenance_cost or 0),
        net_profit_estimate_cents=sum(booking.total_cents for booking in bookings if booking.status != BookingStatus.cancelled) - int(maintenance_cost or 0),
        upcoming_bookings=[serialize_enterprise_booking(booking) for booking in upcoming[:8]],
        document_renewal_alerts=expiring_docs,
        low_performance_vehicles=low_performance[:8],
    )


@router.get("/owner/verification-profile", response_model=OwnerVerificationProfileRead)
def owner_verification_profile(db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.owner))) -> OwnerVerificationProfile:
    profile = ensure_owner_verification_profile(db, current_user.id)
    db.commit()
    db.refresh(profile)
    return profile


@router.post("/fleet-companies", response_model=FleetCompanyRead, status_code=status.HTTP_201_CREATED)
def create_fleet_company(payload: FleetCompanyCreate, db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.owner, *ADMIN_ROLES))) -> FleetCompany:
    company = FleetCompany(owner_id=current_user.id, **payload.model_dump())
    db.add(company)
    add_audit_log(db, current_user, "fleet_company.created", "fleet_company", None, payload.model_dump())
    db.commit()
    db.refresh(company)
    return company


@router.get("/fleet-companies", response_model=list[FleetCompanyRead])
def list_fleet_companies(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> list[FleetCompany]:
    query = db.query(FleetCompany).order_by(FleetCompany.created_at.desc())
    if current_user.role == UserRole.owner:
        query = query.filter(FleetCompany.owner_id == current_user.id)
    elif current_user.role not in ADMIN_ROLES:
        query = query.filter(False)
    return query.limit(100).all()


@router.post("/marketplace/favorites/{car_id}", response_model=FavoriteCarRead, status_code=status.HTTP_201_CREATED)
def save_favorite_car(car_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.renter))) -> FavoriteCarRead:
    car = db.get(Car, car_id)
    if not car or not car.is_active:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Car not found")
    favorite = db.query(FavoriteCar).filter(FavoriteCar.user_id == current_user.id, FavoriteCar.car_id == car_id).first()
    if not favorite:
        favorite = FavoriteCar(user_id=current_user.id, car_id=car_id)
        db.add(favorite)
        db.commit()
        db.refresh(favorite)
    return FavoriteCarRead.model_validate(favorite).model_copy(update={"car": serialize_car(car)})


@router.get("/marketplace/favorites", response_model=list[FavoriteCarRead])
def favorite_cars(db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.renter))) -> list[FavoriteCarRead]:
    favorites = db.query(FavoriteCar).filter(FavoriteCar.user_id == current_user.id).order_by(FavoriteCar.created_at.desc()).all()
    return [FavoriteCarRead.model_validate(item).model_copy(update={"car": serialize_car(db.get(Car, item.car_id)) if db.get(Car, item.car_id) else None}) for item in favorites]


@router.post("/marketplace/saved-searches", response_model=SavedSearchRead, status_code=status.HTTP_201_CREATED)
def create_saved_search(payload: SavedSearchCreate, db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.renter))) -> SavedSearch:
    item = SavedSearch(user_id=current_user.id, **payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.get("/marketplace/saved-searches", response_model=list[SavedSearchRead])
def saved_searches(db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.renter))) -> list[SavedSearch]:
    return db.query(SavedSearch).filter(SavedSearch.user_id == current_user.id).order_by(SavedSearch.created_at.desc()).all()


@router.post("/marketplace/recently-viewed/{car_id}", response_model=RecentlyViewedCarRead, status_code=status.HTTP_201_CREATED)
def mark_recently_viewed(car_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.renter))) -> RecentlyViewedCarRead:
    car = db.get(Car, car_id)
    if not car or not car.is_active:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Car not found")
    item = RecentlyViewedCar(user_id=current_user.id, car_id=car_id)
    db.add(item)
    db.commit()
    db.refresh(item)
    return RecentlyViewedCarRead.model_validate(item).model_copy(update={"car": serialize_car(car)})


@router.get("/marketplace/recently-viewed", response_model=list[RecentlyViewedCarRead])
def recently_viewed(db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.renter))) -> list[RecentlyViewedCarRead]:
    rows = db.query(RecentlyViewedCar).filter(RecentlyViewedCar.user_id == current_user.id).order_by(RecentlyViewedCar.viewed_at.desc()).limit(12).all()
    return [RecentlyViewedCarRead.model_validate(item).model_copy(update={"car": serialize_car(db.get(Car, item.car_id)) if db.get(Car, item.car_id) else None}) for item in rows]


@router.get("/marketplace/compare", response_model=list[VehicleComparisonItem])
def compare_vehicles(car_ids: list[int] = Query(default=[]), db: Session = Depends(get_db)) -> list[VehicleComparisonItem]:
    products = db.query(InsuranceProduct).filter(InsuranceProduct.active.is_(True)).all()
    items = []
    for car in db.query(Car).filter(Car.id.in_(car_ids), Car.is_active.is_(True)).all()[:4]:
        reviews = car.reviews or []
        owner_rating = round(sum(review.rating for review in reviews) / len(reviews), 2) if reviews else None
        profile = db.query(VehicleOperationalProfile).filter(VehicleOperationalProfile.car_id == car.id).first()
        items.append(
            VehicleComparisonItem(
                car=serialize_car(car),
                insurance_options=[InsuranceProductRead.model_validate(product) for product in products],
                deposit_cents=max(car.daily_rate_cents * 3, 250000),
                mileage_limit_km_per_day=250,
                delivery_available=bool(profile and profile.delivery_options),
                cancellation_policy=CancellationPolicyType.moderate,
                owner_rating=owner_rating,
            )
        )
    return items


@router.get("/localization/markets", response_model=list[GeoMarketRead])
def localization_markets(db: Session = Depends(get_db)) -> list[GeoMarket]:
    return db.query(GeoMarket).filter(GeoMarket.active.is_(True)).order_by(GeoMarket.city.asc()).all()


@router.get("/localization/bundle", response_model=LocalizationBundle)
def localization_bundle(db: Session = Depends(get_db)) -> LocalizationBundle:
    cities = db.query(GeoMarket).filter(GeoMarket.active.is_(True)).order_by(GeoMarket.city.asc()).all()
    airports = [{"city": city.city, "airport_name": city.airport_name} for city in cities if city.airport_name]
    return LocalizationBundle(
        supported_languages=["en", "fr", "ar"],
        rtl_languages=["ar"],
        cities=cities,
        airports=airports,
        invoice_profile={"country": "Morocco", "currency": "MAD", "tax_label": "TVA", "identifier_labels": ["CIN", "ICE", "IF"]},
    )


@router.get("/admin/moderation-queue", response_model=list[ModerationQueueItemRead])
def moderation_queue(db: Session = Depends(get_db), _: User = Depends(require_role(*ADMIN_ROLES))) -> list[ModerationQueueItem]:
    return db.query(ModerationQueueItem).order_by(ModerationQueueItem.created_at.desc()).limit(250).all()


@router.get("/admin/financial-control", response_model=AdminFinancialControl)
def admin_financial_control(db: Session = Depends(get_db), _: User = Depends(require_role(*ADMIN_ROLES))) -> AdminFinancialControl:
    paid = db.query(func.coalesce(func.sum(Payment.amount_cents), 0)).filter(Payment.status == PaymentStatus.paid).scalar() or 0
    refunds = db.query(Payment).filter(Payment.status == PaymentStatus.refunded).order_by(Payment.created_at.desc()).limit(20).all()
    deposit_logs = db.query(DepositTransaction).order_by(DepositTransaction.created_at.desc()).limit(50).all()
    city_rows = db.query(Car.location_city, func.coalesce(func.sum(Booking.total_cents), 0)).join(Booking, Booking.car_id == Car.id).group_by(Car.location_city).all()
    category_rows = db.query(Car.category, func.coalesce(func.sum(Booking.total_cents), 0)).join(Booking, Booking.car_id == Car.id).group_by(Car.category).all()
    return AdminFinancialControl(
        commission_rules=db.query(CommissionRule).all(),
        pending_payouts_cents=int(paid * 0.88),
        paid_payouts_cents=int(paid * 0.72),
        failed_payouts=0,
        refund_logs=[{"payment_id": payment.id, "amount_cents": payment.amount_cents, "booking_id": payment.booking_id} for payment in refunds],
        deposit_logs=deposit_logs,
        monthly_revenue=[{"month": "current", "revenue_cents": int(paid)}],
        revenue_by_city={city: int(total or 0) for city, total in city_rows},
        revenue_by_vehicle_category={category: int(total or 0) for category, total in category_rows},
        tax_report={"currency": "MAD", "tax_label": "TVA", "estimated_taxable_revenue_cents": int(paid)},
    )


@router.get("/admin/security-events", response_model=list[SecurityEventRead])
def security_events(db: Session = Depends(get_db), _: User = Depends(require_role(*ADMIN_ROLES))) -> list[SecurityEvent]:
    return db.query(SecurityEvent).order_by(SecurityEvent.created_at.desc()).limit(250).all()


@router.patch("/notifications/{notification_id}/read", response_model=NotificationRead)
def mark_notification_read(notification_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> Notification:
    notification = db.get(Notification, notification_id)
    if not notification or notification.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found")
    notification.read_at = datetime.utcnow()
    db.commit()
    db.refresh(notification)
    return notification


@router.get("/ai/recommendations", response_model=list[AiRecommendationRead])
def ai_recommendations(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> list[AiRecommendationRead]:
    cars = db.query(Car).filter(Car.is_active.is_(True)).order_by(Car.autonomy_score.desc(), Car.daily_rate_cents.asc()).limit(8).all()
    recommendations: list[AiRecommendationRead] = []
    for car in cars:
        reviews = car.reviews or []
        rating_boost = int((sum(review.rating for review in reviews) / len(reviews)) * 5) if reviews else 10
        price_boost = max(0, 30 - int(car.daily_rate_cents / 1000))
        score = min(100, car.autonomy_score + rating_boost + price_boost)
        reasons = ["High autonomy match", "Verified owner inventory"]
        if car.electric:
            reasons.append("Electric mobility preference")
        if current_user.role == UserRole.renter:
            reasons.append("Ranked for renter conversion likelihood")
        recommendations.append(AiRecommendationRead(car=serialize_car(car), score=score, reasons=reasons[:3]))
    return recommendations


@router.get("/ai/pricing/{car_id}", response_model=AiPricingSuggestion)
def ai_pricing(car_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.owner, *ADMIN_ROLES))) -> AiPricingSuggestion:
    car = db.get(Car, car_id)
    if not car or (current_user.role == UserRole.owner and car.owner_id != current_user.id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Car not found")
    bookings = db.query(Booking).filter(Booking.car_id == car_id).count()
    reviews = car.reviews or []
    average_rating = sum(review.rating for review in reviews) / len(reviews) if reviews else 4.2
    demand_index = min(100, 45 + bookings * 8 + int(average_rating * 6))
    multiplier = 1 + max(0, demand_index - 60) / 200
    suggested = int(car.daily_rate_cents * multiplier)
    return AiPricingSuggestion(
        car_id=car_id,
        base_daily_rate_cents=car.daily_rate_cents,
        suggested_daily_rate_cents=suggested,
        demand_index=demand_index,
        confidence=78 if bookings else 58,
        explanation="Suggestion blends booking demand, review strength, vehicle score, and local utilization proxies.",
    )


@router.post("/bookings/{booking_id}/damage-comparison", response_model=DamagePhotoComparisonRead, status_code=status.HTTP_201_CREATED)
def create_damage_photo_comparison(
    booking_id: int,
    payload: DamagePhotoComparisonCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> DamagePhotoComparison:
    booking = db.get(Booking, booking_id)
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    assert_booking_participant_or_admin(current_user, booking)
    pickup = db.query(TripInspection).filter(TripInspection.booking_id == booking.id, TripInspection.inspection_type == TripInspectionType.pickup).order_by(TripInspection.created_at.desc()).first()
    returned = db.query(TripInspection).filter(TripInspection.booking_id == booking.id, TripInspection.inspection_type == TripInspectionType.return_).order_by(TripInspection.created_at.desc()).first()
    before_photos = payload.before_photo_urls or (pickup.photo_urls if pickup else []) or []
    after_photos = payload.after_photo_urls or (returned.photo_urls if returned else []) or []
    scratches = 1 if returned and returned.status == TripInspectionStatus.problem_reported else 0
    scratches += max(0, len(after_photos) - len(before_photos))
    dents = 1 if returned and returned.damage_fee_cents > 0 else 0
    new_damage = scratches > 0 or dents > 0
    findings = payload.ai_findings_json or {
        "summary": "AI-assisted comparison completed",
        "before_photo_count": len(before_photos),
        "after_photo_count": len(after_photos),
        "new_scratches_count": scratches,
        "new_dents_count": dents,
        "confidence": 82 if new_damage else 68,
        "review_recommended": new_damage,
    }
    item = DamagePhotoComparison(
        booking_id=booking.id,
        pickup_inspection_id=pickup.id if pickup else None,
        return_inspection_id=returned.id if returned else None,
        before_photo_urls=before_photos,
        after_photo_urls=after_photos,
        ai_findings_json=findings,
        new_scratches_count=scratches,
        new_dents_count=dents,
        new_damage_detected=new_damage,
        status=DamagePhotoComparisonStatus.admin_review if new_damage else DamagePhotoComparisonStatus.resolved,
    )
    db.add(item)
    if new_damage:
        db.add(ModerationQueueItem(queue_type="damage_photo_comparisons", entity_type="damage_photo_comparison", priority="high", summary=f"AI damage comparison needs review for booking #{booking.id}", metadata_json=findings))
    add_timeline_event(db, booking, "damage.ai_comparison", "AI photo comparison completed", current_user, findings)
    db.commit()
    db.refresh(item)
    return item


@router.get("/admin/damage-comparisons", response_model=list[DamagePhotoComparisonRead])
def list_damage_photo_comparisons(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> list[DamagePhotoComparison]:
    query = db.query(DamagePhotoComparison).order_by(DamagePhotoComparison.created_at.desc())
    if current_user.role == UserRole.owner:
        query = query.join(Booking, DamagePhotoComparison.booking_id == Booking.id).join(Car, Booking.car_id == Car.id).filter(Car.owner_id == current_user.id)
    elif current_user.role == UserRole.renter:
        query = query.join(Booking, DamagePhotoComparison.booking_id == Booking.id).filter(Booking.renter_id == current_user.id)
    elif current_user.role not in ADMIN_ROLES:
        query = query.filter(False)
    return query.limit(250).all()


@router.get("/bookings/{booking_id}/damage-comparison", response_model=list[DamagePhotoComparisonRead])
def booking_damage_photo_comparisons(booking_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> list[DamagePhotoComparison]:
    booking = db.get(Booking, booking_id)
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    assert_booking_participant_or_admin(current_user, booking)
    return db.query(DamagePhotoComparison).filter(DamagePhotoComparison.booking_id == booking.id).order_by(DamagePhotoComparison.created_at.desc()).all()


@router.patch("/admin/damage-comparisons/{comparison_id}/decision", response_model=DamagePhotoComparisonRead)
def decide_damage_photo_comparison(comparison_id: int, payload: DamagePhotoComparisonDecision, db: Session = Depends(get_db), current_user: User = Depends(require_role(*ADMIN_ROLES))) -> DamagePhotoComparison:
    item = db.get(DamagePhotoComparison, comparison_id)
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Damage comparison not found")
    item.status = payload.status
    if payload.owner_confirmed is not None:
        item.owner_confirmed = payload.owner_confirmed
    if payload.renter_disputed is not None:
        item.renter_disputed = payload.renter_disputed
    item.admin_review_notes = payload.admin_review_notes
    item.reviewed_at = datetime.utcnow()
    add_audit_log(db, current_user, "damage_photo_comparison.decision", "damage_photo_comparison", item.id, payload.model_dump())
    db.commit()
    db.refresh(item)
    return item


@router.post("/admin/documents/{document_id}/ocr", response_model=DocumentOcrVerificationRead, status_code=status.HTTP_201_CREATED)
def run_document_ocr(document_id: int, payload: DocumentOcrVerificationCreate, db: Session = Depends(get_db), current_user: User = Depends(require_role(*ADMIN_ROLES))) -> DocumentOcrVerification:
    document = db.get(VerificationDocument, document_id)
    if not document:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")
    reused = payload.reused_document_suspected
    if document.external_reference:
        reused = reused or db.query(VerificationDocument).filter(VerificationDocument.external_reference == document.external_reference, VerificationDocument.id != document.id).count() > 0
    suspicious = payload.fake_document_suspected or reused
    status_value = DocumentOcrStatus.blurry if payload.blurry_document else DocumentOcrStatus.sent_to_admin_review if suspicious else DocumentOcrStatus.extracted
    item = db.query(DocumentOcrVerification).filter(DocumentOcrVerification.document_id == document.id).first()
    if not item:
        item = DocumentOcrVerification(document_id=document.id)
        db.add(item)
    for key, value in payload.model_dump().items():
        setattr(item, key, value)
    item.reused_document_suspected = reused
    item.status = status_value
    if payload.extracted_expiration_date:
        document.expires_at = payload.extracted_expiration_date
    document.metadata_json = {**(document.metadata_json or {}), "ocr_autofill": payload.autofill_profile_json or {}, "ocr_status": status_value.value}
    if status_value in {DocumentOcrStatus.blurry, DocumentOcrStatus.sent_to_admin_review}:
        db.add(ModerationQueueItem(queue_type="document_ocr", entity_type="verification_document", entity_id=str(document.id), priority="high" if suspicious else "normal", summary=f"OCR review needed for {document.kind.value}", metadata_json={"ocr_status": status_value.value, "reused": reused}))
    add_audit_log(db, current_user, "document.ocr", "verification_document", document.id, {"status": status_value.value})
    db.commit()
    db.refresh(item)
    return item


@router.get("/admin/document-ocr", response_model=list[DocumentOcrVerificationRead])
def document_ocr_verifications(db: Session = Depends(get_db), _: User = Depends(require_role(*ADMIN_ROLES))) -> list[DocumentOcrVerification]:
    return db.query(DocumentOcrVerification).order_by(DocumentOcrVerification.created_at.desc()).limit(250).all()


@router.patch("/bookings/{booking_id}/key-handover", response_model=KeyHandoverRead)
def update_key_handover(booking_id: int, payload: KeyHandoverUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> KeyHandoverRecord:
    booking = db.get(Booking, booking_id)
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    assert_booking_participant_or_admin(current_user, booking)
    item = db.query(KeyHandoverRecord).filter(KeyHandoverRecord.booking_id == booking.id).first()
    if not item:
        item = KeyHandoverRecord(booking_id=booking.id)
        db.add(item)
    was_lost = item.lost_key_reported
    now = datetime.utcnow()
    if payload.owner_confirmed:
        item.owner_confirmed_by = current_user.id
        item.owner_confirmed_at = item.owner_confirmed_at or now
        item.status = KeyHandoverStatus.owner_handed_over
    if payload.renter_confirmed:
        item.renter_confirmed_by = current_user.id
        item.renter_confirmed_at = item.renter_confirmed_at or now
        item.status = KeyHandoverStatus.renter_received
    if payload.returned_confirmed:
        item.returned_confirmed_by = current_user.id
        item.returned_confirmed_at = item.returned_confirmed_at or now
        item.status = KeyHandoverStatus.key_returned
    if payload.lost_key_reported:
        item.lost_key_reported = True
        item.lost_key_fee_cents = payload.lost_key_fee_cents
        item.admin_dispute_required = True
        item.status = KeyHandoverStatus.lost_key_reported
        if not was_lost and payload.lost_key_fee_cents:
            booking.extra_fee_cents += payload.lost_key_fee_cents
            booking.total_cents += payload.lost_key_fee_cents
        db.add(ModerationQueueItem(queue_type="key_disputes", entity_type="booking", entity_id=str(booking.id), priority="high", summary=f"Lost key reported for booking #{booking.id}", metadata_json={"lost_key_fee_cents": payload.lost_key_fee_cents}))
    item.spare_key_status = payload.spare_key_status
    item.admin_dispute_required = item.admin_dispute_required or payload.admin_dispute_required
    item.notes = payload.notes
    add_timeline_event(db, booking, "key_handover.updated", f"Key handover: {item.status.value}", current_user)
    db.commit()
    db.refresh(item)
    return item


@router.get("/bookings/{booking_id}/key-handover", response_model=KeyHandoverRead | None)
def get_key_handover(booking_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> KeyHandoverRecord | None:
    booking = db.get(Booking, booking_id)
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    assert_booking_participant_or_admin(current_user, booking)
    return db.query(KeyHandoverRecord).filter(KeyHandoverRecord.booking_id == booking.id).first()


@router.get("/admin/key-handovers", response_model=list[KeyHandoverRead])
def key_handovers(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> list[KeyHandoverRecord]:
    query = db.query(KeyHandoverRecord).order_by(KeyHandoverRecord.created_at.desc())
    if current_user.role == UserRole.owner:
        query = query.join(Booking, KeyHandoverRecord.booking_id == Booking.id).join(Car, Booking.car_id == Car.id).filter(Car.owner_id == current_user.id)
    elif current_user.role == UserRole.renter:
        query = query.join(Booking, KeyHandoverRecord.booking_id == Booking.id).filter(Booking.renter_id == current_user.id)
    elif current_user.role not in ADMIN_ROLES:
        query = query.filter(False)
    return query.limit(250).all()


@router.post("/bookings/{booking_id}/cleanliness-score", response_model=VehicleCleanlinessScoreRead, status_code=status.HTTP_201_CREATED)
def create_cleanliness_score(booking_id: int, payload: VehicleCleanlinessScoreCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> VehicleCleanlinessScore:
    booking = db.get(Booking, booking_id)
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    assert_booking_participant_or_admin(current_user, booking)
    status_value = PolicyViolationStatus.admin_review if payload.cleaning_fee_requested_cents or payload.trash_left or payload.smell_or_smoke_report else PolicyViolationStatus.approved
    item = VehicleCleanlinessScore(booking_id=booking.id, **payload.model_dump(), status=status_value)
    db.add(item)
    if payload.cleaning_fee_requested_cents:
        db.add(ModerationQueueItem(queue_type="cleaning_claims", entity_type="booking", entity_id=str(booking.id), priority="normal", summary=f"Cleaning fee requested for booking #{booking.id}", metadata_json={"fee_cents": payload.cleaning_fee_requested_cents}))
    add_timeline_event(db, booking, "cleanliness.scored", "Vehicle cleanliness scored", current_user, {"interior": payload.interior_score, "exterior": payload.exterior_score})
    db.commit()
    db.refresh(item)
    return item


@router.get("/admin/cleanliness-scores", response_model=list[VehicleCleanlinessScoreRead])
def cleanliness_scores(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> list[VehicleCleanlinessScore]:
    query = db.query(VehicleCleanlinessScore).order_by(VehicleCleanlinessScore.created_at.desc())
    if current_user.role == UserRole.owner:
        query = query.join(Booking, VehicleCleanlinessScore.booking_id == Booking.id).join(Car, Booking.car_id == Car.id).filter(Car.owner_id == current_user.id)
    elif current_user.role == UserRole.renter:
        query = query.join(Booking, VehicleCleanlinessScore.booking_id == Booking.id).filter(Booking.renter_id == current_user.id)
    elif current_user.role not in ADMIN_ROLES:
        query = query.filter(False)
    return query.limit(250).all()


@router.put("/owner/vehicles/{car_id}/policy", response_model=VehicleUsagePolicyRead)
def upsert_vehicle_usage_policy(car_id: int, payload: VehicleUsagePolicyUpsert, db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.owner, *ADMIN_ROLES))) -> VehicleUsagePolicy:
    assert_car_owner_or_admin(db, car_id, current_user)
    item = db.query(VehicleUsagePolicy).filter(VehicleUsagePolicy.car_id == car_id).first()
    if not item:
        item = VehicleUsagePolicy(car_id=car_id)
        db.add(item)
    for key, value in payload.model_dump().items():
        setattr(item, key, value)
    item.updated_by = current_user.id
    db.commit()
    db.refresh(item)
    return item


@router.get("/owner/vehicles/{car_id}/policy", response_model=VehicleUsagePolicyRead | None)
def get_vehicle_usage_policy(car_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> VehicleUsagePolicy | None:
    car = db.get(Car, car_id)
    if not car:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Car not found")
    if current_user.role not in ADMIN_ROLES and current_user.id != car.owner_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Vehicle policy is private")
    return db.query(VehicleUsagePolicy).filter(VehicleUsagePolicy.car_id == car_id).first()


@router.get("/owner/vehicle-policies", response_model=list[VehicleUsagePolicyRead])
def vehicle_usage_policies(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> list[VehicleUsagePolicy]:
    query = db.query(VehicleUsagePolicy).order_by(VehicleUsagePolicy.updated_at.desc())
    if current_user.role == UserRole.owner:
        car_ids = [row[0] for row in db.query(Car.id).filter(Car.owner_id == current_user.id).all()]
        query = query.filter(VehicleUsagePolicy.car_id.in_(car_ids)) if car_ids else query.filter(False)
    elif current_user.role not in ADMIN_ROLES:
        query = query.filter(False)
    return query.limit(250).all()


@router.post("/bookings/{booking_id}/policy-violations", response_model=PolicyViolationRead, status_code=status.HTTP_201_CREATED)
def create_policy_violation(booking_id: int, payload: PolicyViolationCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> PolicyViolationReport:
    booking = db.get(Booking, booking_id)
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    assert_booking_participant_or_admin(current_user, booking)
    item = PolicyViolationReport(booking_id=booking.id, car_id=booking.car_id, reporter_id=current_user.id, **payload.model_dump())
    db.add(item)
    db.add(ModerationQueueItem(queue_type="policy_violations", entity_type="policy_violation", priority="normal", summary=f"Policy violation reported for booking #{booking.id}", metadata_json={"type": payload.violation_type.value}))
    db.commit()
    db.refresh(item)
    return item


@router.get("/policy-violations", response_model=list[PolicyViolationRead])
def policy_violations(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> list[PolicyViolationReport]:
    query = db.query(PolicyViolationReport).order_by(PolicyViolationReport.created_at.desc())
    if current_user.role == UserRole.owner:
        query = query.join(Car, PolicyViolationReport.car_id == Car.id).filter(Car.owner_id == current_user.id)
    elif current_user.role == UserRole.renter:
        query = query.join(Booking, PolicyViolationReport.booking_id == Booking.id).filter(Booking.renter_id == current_user.id)
    elif current_user.role not in ADMIN_ROLES:
        query = query.filter(False)
    return query.limit(250).all()


@router.patch("/admin/policy-violations/{violation_id}/decision", response_model=PolicyViolationRead)
def decide_policy_violation(violation_id: int, payload: PolicyViolationDecision, db: Session = Depends(get_db), current_user: User = Depends(require_role(*ADMIN_ROLES))) -> PolicyViolationReport:
    item = db.get(PolicyViolationReport, violation_id)
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Policy violation not found")
    item.status = payload.status
    item.admin_decision = payload.admin_decision
    if payload.status in {PolicyViolationStatus.approved, PolicyViolationStatus.charged, PolicyViolationStatus.rejected}:
        item.resolved_at = datetime.utcnow()
    if payload.status in {PolicyViolationStatus.approved, PolicyViolationStatus.charged} and payload.approved_fee_cents:
        booking = db.get(Booking, item.booking_id)
        booking.extra_fee_cents += payload.approved_fee_cents
        booking.total_cents += payload.approved_fee_cents
    add_audit_log(db, current_user, "policy_violation.decision", "policy_violation", item.id, payload.model_dump())
    db.commit()
    db.refresh(item)
    return item


@router.post("/bookings/{booking_id}/traffic-fines", response_model=TrafficFineReportRead, status_code=status.HTTP_201_CREATED)
def create_traffic_fine(booking_id: int, payload: TrafficFineReportCreate, db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.owner, *ADMIN_ROLES))) -> TrafficFineReport:
    booking = db.get(Booking, booking_id)
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    assert_booking_participant_or_admin(current_user, booking)
    item = TrafficFineReport(booking_id=booking.id, **payload.model_dump(), status=ChargeReviewStatus.pending_admin_review)
    db.add(item)
    db.add(ModerationQueueItem(queue_type="traffic_fines", entity_type="traffic_fine", priority="normal", summary=f"Traffic fine requires verification for booking #{booking.id}", metadata_json={"amount_cents": payload.amount_cents}))
    db.commit()
    db.refresh(item)
    return item


@router.get("/traffic-fines", response_model=list[TrafficFineReportRead])
def traffic_fines(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> list[TrafficFineReport]:
    query = db.query(TrafficFineReport).order_by(TrafficFineReport.created_at.desc())
    if current_user.role == UserRole.owner:
        query = query.join(Booking, TrafficFineReport.booking_id == Booking.id).join(Car, Booking.car_id == Car.id).filter(Car.owner_id == current_user.id)
    elif current_user.role == UserRole.renter:
        query = query.join(Booking, TrafficFineReport.booking_id == Booking.id).filter(Booking.renter_id == current_user.id)
    elif current_user.role not in ADMIN_ROLES:
        query = query.filter(False)
    return query.limit(250).all()


@router.patch("/admin/traffic-fines/{fine_id}/decision", response_model=TrafficFineReportRead)
def decide_traffic_fine(fine_id: int, payload: TrafficFineDecision, db: Session = Depends(get_db), current_user: User = Depends(require_role(*ADMIN_ROLES))) -> TrafficFineReport:
    item = db.get(TrafficFineReport, fine_id)
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Traffic fine not found")
    item.status = payload.status
    item.renter_charged = payload.renter_charged
    item.renter_disputed = payload.renter_disputed
    item.payment_status = payload.payment_status
    item.admin_verified_by = current_user.id
    item.admin_verified_at = datetime.utcnow()
    if payload.renter_charged:
        booking = db.get(Booking, item.booking_id)
        booking.extra_fee_cents += item.amount_cents
        booking.total_cents += item.amount_cents
    db.commit()
    db.refresh(item)
    return item


@router.post("/bookings/{booking_id}/toll-fees", response_model=TollFeeReportRead, status_code=status.HTTP_201_CREATED)
def create_toll_fee(booking_id: int, payload: TollFeeReportCreate, db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.owner, *ADMIN_ROLES))) -> TollFeeReport:
    booking = db.get(Booking, booking_id)
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    assert_booking_participant_or_admin(current_user, booking)
    item = TollFeeReport(booking_id=booking.id, **payload.model_dump(), status=ChargeReviewStatus.pending_admin_review if payload.admin_review_required else ChargeReviewStatus.approved)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.get("/toll-fees", response_model=list[TollFeeReportRead])
def toll_fees(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> list[TollFeeReport]:
    query = db.query(TollFeeReport).order_by(TollFeeReport.created_at.desc())
    if current_user.role == UserRole.owner:
        query = query.join(Booking, TollFeeReport.booking_id == Booking.id).join(Car, Booking.car_id == Car.id).filter(Car.owner_id == current_user.id)
    elif current_user.role == UserRole.renter:
        query = query.join(Booking, TollFeeReport.booking_id == Booking.id).filter(Booking.renter_id == current_user.id)
    elif current_user.role not in ADMIN_ROLES:
        query = query.filter(False)
    return query.limit(250).all()


@router.patch("/admin/toll-fees/{toll_id}/decision", response_model=TollFeeReportRead)
def decide_toll_fee(toll_id: int, payload: TollFeeDecision, db: Session = Depends(get_db), current_user: User = Depends(require_role(*ADMIN_ROLES))) -> TollFeeReport:
    item = db.get(TollFeeReport, toll_id)
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Toll fee not found")
    item.status = payload.status
    item.disputed = payload.disputed
    item.payment_status = payload.payment_status
    if payload.status in {ChargeReviewStatus.approved, ChargeReviewStatus.paid, ChargeReviewStatus.rejected}:
        item.resolved_at = datetime.utcnow()
    if payload.status in {ChargeReviewStatus.approved, ChargeReviewStatus.paid}:
        booking = db.get(Booking, item.booking_id)
        booking.extra_fee_cents += item.amount_cents
        booking.total_cents += item.amount_cents
    add_audit_log(db, current_user, "toll_fee.decision", "toll_fee", item.id, payload.model_dump())
    db.commit()
    db.refresh(item)
    return item


@router.post("/bookings/{booking_id}/accident-report", response_model=AccidentReportRead, status_code=status.HTTP_201_CREATED)
def create_accident_report(booking_id: int, payload: AccidentReportCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> AccidentReport:
    booking = db.get(Booking, booking_id)
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    assert_booking_participant_or_admin(current_user, booking)
    claim_id = f"INS-{booking.id}-{int(datetime.utcnow().timestamp())}"
    item = AccidentReport(booking_id=booking.id, reporter_id=current_user.id, **payload.model_dump(), insurance_claim_id=claim_id, vehicle_marked_unavailable=True, status=AccidentReportStatus.insurance_claim_created)
    booking.car.is_active = False
    profile = db.query(VehicleOperationalProfile).filter(VehicleOperationalProfile.car_id == booking.car_id).first()
    if profile:
        profile.status = VehicleStatus.suspended
    db.add(item)
    db.add(VehicleImmobilizationRecord(car_id=booking.car_id, status=VehicleImmobilizationStatus.accident_reported, reason="Accident report opened", started_by=current_user.id))
    db.add(Notification(user_id=booking.car.owner_id, channel=NotificationChannel.in_app, title="Accident report opened", body=f"Booking #{booking.id} has an accident report.", metadata_json={"booking_id": booking.id, "claim_id": claim_id}))
    db.add(ModerationQueueItem(queue_type="accident_reports", entity_type="accident_report", priority="critical", summary=f"Accident report for booking #{booking.id}", metadata_json={"claim_id": claim_id}))
    add_timeline_event(db, booking, "accident.reported", "Accident report opened", current_user, {"insurance_claim_id": claim_id})
    db.commit()
    db.refresh(item)
    return item


@router.get("/accident-reports", response_model=list[AccidentReportRead])
def accident_reports(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> list[AccidentReport]:
    query = db.query(AccidentReport).order_by(AccidentReport.created_at.desc())
    if current_user.role == UserRole.owner:
        query = query.join(Booking, AccidentReport.booking_id == Booking.id).join(Car, Booking.car_id == Car.id).filter(Car.owner_id == current_user.id)
    elif current_user.role == UserRole.renter:
        query = query.join(Booking, AccidentReport.booking_id == Booking.id).filter(Booking.renter_id == current_user.id)
    elif current_user.role not in ADMIN_ROLES:
        query = query.filter(False)
    return query.limit(250).all()


@router.post("/admin/vehicles/{car_id}/immobilization", response_model=VehicleImmobilizationRead, status_code=status.HTTP_201_CREATED)
def create_vehicle_immobilization(car_id: int, payload: VehicleImmobilizationCreate, db: Session = Depends(get_db), current_user: User = Depends(require_role(*ADMIN_ROLES))) -> VehicleImmobilizationRecord:
    car = db.get(Car, car_id)
    if not car:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Car not found")
    item = VehicleImmobilizationRecord(car_id=car.id, **payload.model_dump(), started_by=current_user.id)
    car.is_active = payload.status == VehicleImmobilizationStatus.active
    profile = db.query(VehicleOperationalProfile).filter(VehicleOperationalProfile.car_id == car.id).first()
    if profile and payload.status != VehicleImmobilizationStatus.active:
        profile.status = VehicleStatus.suspended
    db.add(item)
    add_audit_log(db, current_user, "vehicle.immobilized", "car", car.id, payload.model_dump())
    db.commit()
    db.refresh(item)
    return item


@router.patch("/admin/immobilizations/{record_id}/resolve", response_model=VehicleImmobilizationRead)
def resolve_vehicle_immobilization(record_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_role(*ADMIN_ROLES))) -> VehicleImmobilizationRecord:
    item = db.get(VehicleImmobilizationRecord, record_id)
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Immobilization not found")
    item.active = False
    item.resolved_by = current_user.id
    item.resolved_at = datetime.utcnow()
    car = db.get(Car, item.car_id)
    if car and not db.query(VehicleImmobilizationRecord).filter(VehicleImmobilizationRecord.car_id == car.id, VehicleImmobilizationRecord.active.is_(True), VehicleImmobilizationRecord.id != item.id).first():
        car.is_active = True
    db.commit()
    db.refresh(item)
    return item


@router.get("/admin/immobilizations", response_model=list[VehicleImmobilizationRead])
def vehicle_immobilizations(db: Session = Depends(get_db), _: User = Depends(require_role(*ADMIN_ROLES))) -> list[VehicleImmobilizationRecord]:
    return db.query(VehicleImmobilizationRecord).order_by(VehicleImmobilizationRecord.started_at.desc()).limit(250).all()


@router.post("/admin/fraud-rules", response_model=SmartFraudRuleRead, status_code=status.HTTP_201_CREATED)
def create_fraud_rule(payload: SmartFraudRuleCreate, db: Session = Depends(get_db), current_user: User = Depends(require_role(*ADMIN_ROLES))) -> SmartFraudRule:
    item = SmartFraudRule(**payload.model_dump(), created_by=current_user.id)
    db.add(item)
    add_audit_log(db, current_user, "fraud_rule.created", "smart_fraud_rule", None, payload.model_dump())
    db.commit()
    db.refresh(item)
    return item


@router.get("/admin/fraud-rules", response_model=list[SmartFraudRuleRead])
def fraud_rules(db: Session = Depends(get_db), _: User = Depends(require_role(*ADMIN_ROLES))) -> list[SmartFraudRule]:
    return db.query(SmartFraudRule).order_by(SmartFraudRule.created_at.desc()).limit(250).all()


@router.post("/admin/fraud-rules/evaluate", response_model=FraudRuleEvaluationResult)
def evaluate_fraud_rules(payload: FraudRuleEvaluationRequest, db: Session = Depends(get_db), _: User = Depends(require_role(*ADMIN_ROLES))) -> FraudRuleEvaluationResult:
    context = payload.context_json
    matched: list[SmartFraudRule] = []
    for rule in db.query(SmartFraudRule).filter(SmartFraudRule.active.is_(True)).all():
        conditions = rule.conditions_json or {}
        ok = True
        if "account_age_hours_lt" in conditions:
            ok = ok and float(context.get("account_age_hours", 999999)) < float(conditions["account_age_hours_lt"])
        if "car_price_cents_gte" in conditions:
            ok = ok and int(context.get("car_price_cents", 0)) >= int(conditions["car_price_cents_gte"])
        if "deposit_failures_gte" in conditions:
            ok = ok and int(context.get("deposit_failures", 0)) >= int(conditions["deposit_failures_gte"])
        if "phone_account_count_gte" in conditions:
            ok = ok and int(context.get("phone_account_count", 0)) >= int(conditions["phone_account_count_gte"])
        if "duplicate_license_plate" in conditions:
            ok = ok and bool(context.get("duplicate_license_plate")) == bool(conditions["duplicate_license_plate"])
        if ok:
            matched.append(rule)
    actions = [rule.action.value for rule in matched]
    return FraudRuleEvaluationResult(matched_rules=[SmartFraudRuleRead.model_validate(rule) for rule in matched], actions=actions, manual_review_required=FraudRuleAction.require_manual_review.value in actions or FraudRuleAction.block_booking.value in actions)


@router.post("/admin/notes", response_model=InternalAdminNoteRead, status_code=status.HTTP_201_CREATED)
def create_admin_note(payload: InternalAdminNoteCreate, db: Session = Depends(get_db), current_user: User = Depends(require_role(*ADMIN_ROLES))) -> InternalAdminNote:
    item = InternalAdminNote(**payload.model_dump(), created_by=current_user.id)
    db.add(item)
    add_audit_log(db, current_user, "admin_note.created", payload.entity_type, payload.entity_id, {"private": payload.private})
    db.commit()
    db.refresh(item)
    return item


@router.get("/admin/notes", response_model=list[InternalAdminNoteRead])
def admin_notes(entity_type: str | None = None, entity_id: str | None = None, db: Session = Depends(get_db), _: User = Depends(require_role(*ADMIN_ROLES))) -> list[InternalAdminNote]:
    query = db.query(InternalAdminNote).order_by(InternalAdminNote.created_at.desc())
    if entity_type:
        query = query.filter(InternalAdminNote.entity_type == entity_type)
    if entity_id:
        query = query.filter(InternalAdminNote.entity_id == entity_id)
    return query.limit(250).all()


@router.post("/user-reports", response_model=UserReportRead, status_code=status.HTTP_201_CREATED)
def create_user_report(payload: UserReportCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> UserReport:
    item = UserReport(reporter_id=current_user.id, **payload.model_dump())
    db.add(item)
    db.add(ModerationQueueItem(queue_type="user_reports", entity_type="user_report", priority="normal", summary=f"User report: {payload.report_type.value}", metadata_json={"reported_user_id": payload.reported_user_id}))
    db.commit()
    db.refresh(item)
    return item


@router.get("/admin/user-reports", response_model=list[UserReportRead])
def admin_user_reports(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> list[UserReport]:
    query = db.query(UserReport).order_by(UserReport.created_at.desc())
    if current_user.role not in ADMIN_ROLES:
        query = query.filter(UserReport.reporter_id == current_user.id)
    return query.limit(250).all()


@router.patch("/admin/user-reports/{report_id}", response_model=UserReportRead)
def update_user_report(report_id: int, payload: UserReportUpdate, db: Session = Depends(get_db), current_user: User = Depends(require_role(*ADMIN_ROLES))) -> UserReport:
    item = db.get(UserReport, report_id)
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User report not found")
    item.status = payload.status
    item.admin_notes = payload.admin_notes
    if payload.status in {UserReportStatus.action_taken, UserReportStatus.dismissed, UserReportStatus.closed}:
        item.resolved_at = datetime.utcnow()
    add_audit_log(db, current_user, "user_report.updated", "user_report", item.id, payload.model_dump())
    db.commit()
    db.refresh(item)
    return item


@router.put("/owner/vehicles/{car_id}/safety-checklist", response_model=VehicleSafetyChecklistRead)
def upsert_safety_checklist(car_id: int, payload: VehicleSafetyChecklistUpsert, db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.owner, *ADMIN_ROLES))) -> VehicleSafetyChecklist:
    assert_car_owner_or_admin(db, car_id, current_user)
    item = db.query(VehicleSafetyChecklist).filter(VehicleSafetyChecklist.car_id == car_id).first()
    if not item:
        item = VehicleSafetyChecklist(car_id=car_id)
        db.add(item)
    for key, value in payload.model_dump().items():
        setattr(item, key, value)
    item.completed_by = current_user.id
    item.completed_at = datetime.utcnow()
    db.commit()
    db.refresh(item)
    return item


@router.get("/owner/vehicles/{car_id}/safety-checklist", response_model=VehicleSafetyChecklistRead | None)
def get_safety_checklist(car_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> VehicleSafetyChecklist | None:
    assert_car_owner_or_admin(db, car_id, current_user)
    return db.query(VehicleSafetyChecklist).filter(VehicleSafetyChecklist.car_id == car_id).first()


@router.get("/admin/safety-checklists", response_model=list[VehicleSafetyChecklistRead])
def safety_checklists(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> list[VehicleSafetyChecklist]:
    query = db.query(VehicleSafetyChecklist).order_by(VehicleSafetyChecklist.completed_at.desc())
    if current_user.role == UserRole.owner:
        car_ids = [row[0] for row in db.query(Car.id).filter(Car.owner_id == current_user.id).all()]
        query = query.filter(VehicleSafetyChecklist.car_id.in_(car_ids)) if car_ids else query.filter(False)
    elif current_user.role not in ADMIN_ROLES:
        query = query.filter(False)
    return query.limit(250).all()


def build_booking_risk_assessment(db: Session, booking: Booking) -> BookingRiskAssessment:
    profile = get_or_create_trust_profile(db, booking.renter_id)
    docs = db.query(VerificationDocument).filter(VerificationDocument.user_id == booking.renter_id, VerificationDocument.status.in_([DocumentStatus.valid, DocumentStatus.approved])).count()
    disputes = db.query(Dispute).filter(Dispute.user_id == booking.renter_id).count()
    damages = db.query(DamageClaim).filter(DamageClaim.renter_id == booking.renter_id).count()
    trip_days = max(1, (booking.end_date - booking.start_date).days + 1)
    score = min(100, profile.risk_score + disputes * 8 + damages * 12 + (15 if booking.car.daily_rate_cents >= 12000 else 0) + (10 if trip_days >= 7 else 0) - min(20, docs * 5))
    label = BookingRiskLabel.low_risk
    if score >= 80:
        label = BookingRiskLabel.requires_manual_review
    elif score >= 60:
        label = BookingRiskLabel.high_risk
    elif score >= 35:
        label = BookingRiskLabel.medium_risk
    factors = {"renter_risk_score": profile.risk_score, "verified_documents": docs, "previous_disputes": disputes, "damage_history": damages, "car_daily_rate_cents": booking.car.daily_rate_cents, "trip_days": trip_days}
    item = db.query(BookingRiskAssessment).filter(BookingRiskAssessment.booking_id == booking.id).first()
    if not item:
        item = BookingRiskAssessment(booking_id=booking.id)
        db.add(item)
    item.score = score
    item.risk_label = label
    item.factors_json = factors
    item.manual_review_required = label in {BookingRiskLabel.high_risk, BookingRiskLabel.requires_manual_review}
    booking.manual_review_required = booking.manual_review_required or item.manual_review_required
    return item


@router.get("/bookings/{booking_id}/risk-assessment", response_model=BookingRiskAssessmentRead)
def booking_risk_assessment(booking_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> BookingRiskAssessment:
    booking = db.get(Booking, booking_id)
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    assert_booking_participant_or_admin(current_user, booking)
    item = build_booking_risk_assessment(db, booking)
    db.commit()
    db.refresh(item)
    return item


@router.get("/admin/booking-risk-assessments", response_model=list[BookingRiskAssessmentRead])
def booking_risk_assessments(db: Session = Depends(get_db), _: User = Depends(require_role(*ADMIN_ROLES))) -> list[BookingRiskAssessment]:
    for booking in db.query(Booking).order_by(Booking.created_at.desc()).limit(50).all():
        build_booking_risk_assessment(db, booking)
    db.commit()
    return db.query(BookingRiskAssessment).order_by(BookingRiskAssessment.updated_at.desc()).limit(250).all()


@router.post("/admin/education", response_model=EducationArticleRead, status_code=status.HTTP_201_CREATED)
def create_education_article(payload: EducationArticleCreate, db: Session = Depends(get_db), current_user: User = Depends(require_role(*ADMIN_ROLES))) -> EducationArticle:
    item = EducationArticle(**payload.model_dump())
    db.add(item)
    add_audit_log(db, current_user, "education_article.created", "education_article", payload.slug, payload.model_dump())
    db.commit()
    db.refresh(item)
    return item


@router.get("/education/{audience}", response_model=list[EducationArticleRead])
def education_articles(audience: EducationAudience, db: Session = Depends(get_db)) -> list[EducationArticle]:
    return db.query(EducationArticle).filter(EducationArticle.audience == audience, EducationArticle.active.is_(True)).order_by(EducationArticle.section.asc(), EducationArticle.title.asc()).all()


@router.post("/admin/announcements", response_model=AdminAnnouncementRead, status_code=status.HTTP_201_CREATED)
def create_announcement(payload: AdminAnnouncementCreate, db: Session = Depends(get_db), current_user: User = Depends(require_role(*ADMIN_ROLES))) -> AdminAnnouncement:
    item = AdminAnnouncement(**payload.model_dump(), created_by=current_user.id, sent_at=datetime.utcnow())
    db.add(item)
    add_audit_log(db, current_user, "announcement.created", "admin_announcement", None, payload.model_dump())
    db.commit()
    db.refresh(item)
    return item


@router.get("/admin/announcements", response_model=list[AdminAnnouncementRead])
def admin_announcements(db: Session = Depends(get_db), _: User = Depends(require_role(*ADMIN_ROLES))) -> list[AdminAnnouncement]:
    return db.query(AdminAnnouncement).order_by(AdminAnnouncement.created_at.desc()).limit(250).all()


@router.get("/announcements", response_model=list[AdminAnnouncementRead])
def announcements(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> list[AdminAnnouncement]:
    query = db.query(AdminAnnouncement).filter(AdminAnnouncement.active.is_(True)).order_by(AdminAnnouncement.created_at.desc())
    if current_user.role == UserRole.owner:
        query = query.filter(AdminAnnouncement.target.in_([AnnouncementTarget.all_users, AnnouncementTarget.owners_only]))
    elif current_user.role == UserRole.renter:
        query = query.filter(AdminAnnouncement.target.in_([AnnouncementTarget.all_users, AnnouncementTarget.renters_only]))
    return query.limit(50).all()


@router.post("/admin/commission-experiments", response_model=CommissionExperimentRead, status_code=status.HTTP_201_CREATED)
def create_commission_experiment(payload: CommissionExperimentCreate, db: Session = Depends(get_db), current_user: User = Depends(require_role(*ADMIN_ROLES))) -> CommissionExperiment:
    item = CommissionExperiment(**payload.model_dump(), created_by=current_user.id)
    db.add(item)
    add_audit_log(db, current_user, "commission_experiment.created", "commission_experiment", None, payload.model_dump())
    db.commit()
    db.refresh(item)
    return item


@router.get("/admin/commission-experiments", response_model=list[CommissionExperimentRead])
def commission_experiments(db: Session = Depends(get_db), _: User = Depends(require_role(*ADMIN_ROLES))) -> list[CommissionExperiment]:
    return db.query(CommissionExperiment).order_by(CommissionExperiment.created_at.desc()).limit(250).all()


@router.post("/owner/import-jobs", response_model=VehicleImportJobRead, status_code=status.HTTP_201_CREATED)
def create_vehicle_import_job(payload: VehicleImportJobCreate, db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.owner, *ADMIN_ROLES))) -> VehicleImportJob:
    failed = 0 if payload.total_rows < 5 else max(1, payload.total_rows // 20)
    processed = max(0, payload.total_rows - failed)
    item = VehicleImportJob(owner_id=current_user.id, **payload.model_dump(), processed_rows=processed, failed_rows=failed, status=ImportJobStatus.completed if failed == 0 else ImportJobStatus.partially_completed, result_json={"bulk_photo_upload": True, "bulk_pricing_update": True, "bulk_availability_update": True, "bulk_document_upload": True}, completed_at=datetime.utcnow())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.get("/owner/import-jobs", response_model=list[VehicleImportJobRead])
def vehicle_import_jobs(db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.owner, *ADMIN_ROLES))) -> list[VehicleImportJob]:
    query = db.query(VehicleImportJob).order_by(VehicleImportJob.created_at.desc())
    if current_user.role == UserRole.owner:
        query = query.filter(VehicleImportJob.owner_id == current_user.id)
    return query.limit(250).all()


@router.post("/admin/backups", response_model=DatabaseBackupRead, status_code=status.HTTP_201_CREATED)
def create_database_backup(scheduled: bool = False, db: Session = Depends(get_db), current_user: User = Depends(require_role(*ADMIN_ROLES))) -> DatabaseBackup:
    timestamp = int(datetime.utcnow().timestamp())
    item = DatabaseBackup(created_by=current_user.id, status=BackupStatus.completed, backup_url=f"/uploads/backups/qabila-{timestamp}.sqlite.gz", size_bytes=5242880, health_status="healthy", scheduled=scheduled, completed_at=datetime.utcnow())
    db.add(item)
    add_audit_log(db, current_user, "database_backup.created", "database_backup", None, {"scheduled": scheduled})
    db.commit()
    db.refresh(item)
    return item


@router.get("/admin/backups", response_model=list[DatabaseBackupRead])
def database_backups(db: Session = Depends(get_db), _: User = Depends(require_role(*ADMIN_ROLES))) -> list[DatabaseBackup]:
    return db.query(DatabaseBackup).order_by(DatabaseBackup.created_at.desc()).limit(100).all()


@router.patch("/admin/backups/{backup_id}/restore", response_model=DatabaseBackupRead)
def restore_database_backup(backup_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_role(*ADMIN_ROLES))) -> DatabaseBackup:
    item = db.get(DatabaseBackup, backup_id)
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Backup not found")
    item.status = BackupStatus.restored
    item.restored_at = datetime.utcnow()
    add_audit_log(db, current_user, "database_backup.restored", "database_backup", backup_id)
    db.commit()
    db.refresh(item)
    return item
