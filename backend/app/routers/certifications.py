from datetime import datetime
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.deps import require_role
from app.models import CertificationStatus, LegalCertification, User, UserRole
from app.schemas import CertificationDecision, CertificationRead


router = APIRouter(prefix="/certifications", tags=["certifications"])

ALLOWED_CERT_TYPES = {"application/pdf", "image/png", "image/jpeg"}


def save_certificate_file(file: UploadFile | None) -> str | None:
    if file is None:
        return None
    if file.content_type not in ALLOWED_CERT_TYPES:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Certificate must be PDF, PNG, or JPG")

    settings = get_settings()
    upload_dir = Path(settings.upload_dir) / "certifications"
    upload_dir.mkdir(parents=True, exist_ok=True)
    suffix = Path(file.filename or "").suffix.lower() or ".bin"
    target = upload_dir / f"{uuid4().hex}{suffix}"
    with target.open("wb") as buffer:
        buffer.write(file.file.read())
    return f"/{target.as_posix()}"


@router.post("", response_model=CertificationRead, status_code=status.HTTP_201_CREATED)
def submit_certification(
    document_name: str = Form(...),
    issuing_authority: str = Form(...),
    certificate_number: str = Form(...),
    file: UploadFile | None = File(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.owner)),
) -> LegalCertification:
    file_url = save_certificate_file(file)
    certification = current_user.certification
    if certification:
        certification.document_name = document_name
        certification.issuing_authority = issuing_authority
        certification.certificate_number = certificate_number
        certification.file_url = file_url or certification.file_url
        certification.status = CertificationStatus.pending
        certification.submitted_at = datetime.utcnow()
        certification.verified_at = None
        certification.rejection_reason = None
    else:
        certification = LegalCertification(
            owner_id=current_user.id,
            document_name=document_name,
            issuing_authority=issuing_authority,
            certificate_number=certificate_number,
            file_url=file_url,
        )
        db.add(certification)
    db.commit()
    db.refresh(certification)
    return certification


@router.get("/me", response_model=CertificationRead | None)
def my_certification(current_user: User = Depends(require_role(UserRole.owner))) -> LegalCertification | None:
    return current_user.certification


@router.patch("/{certification_id}/decision", response_model=CertificationRead)
def decide_certification(
    certification_id: int,
    payload: CertificationDecision,
    db: Session = Depends(get_db),
    _: User = Depends(require_role(UserRole.admin)),
) -> LegalCertification:
    certification = db.get(LegalCertification, certification_id)
    if not certification:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Certification not found")

    certification.status = payload.status
    certification.verified_at = datetime.utcnow() if payload.status == CertificationStatus.verified else None
    certification.rejection_reason = payload.rejection_reason if payload.status == CertificationStatus.rejected else None
    db.commit()
    db.refresh(certification)
    return certification
