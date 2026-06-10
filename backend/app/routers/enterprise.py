from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.deps import get_current_user, require_role
from app.models import (
    AuditLog,
    Booking,
    BookingStatus,
    Car,
    ChatMessage,
    CommissionRule,
    Conversation,
    Coupon,
    Dispute,
    DisputeStatus,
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
    AdminAnalytics,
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
