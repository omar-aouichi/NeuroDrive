from collections.abc import Callable
from datetime import datetime

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import decode_access_token
from app.models import AdminImpersonationSession, AuditLog, User, UserRole


bearer_scheme = HTTPBearer(auto_error=False)


def audit_impersonation_request(db: Session, request: Request, payload: dict, target_user_id: int, allowed: bool) -> None:
    session_id = payload.get("impersonation_session_id")
    admin_id = payload.get("impersonated_by")
    if not session_id or not admin_id:
        return
    session = db.get(AdminImpersonationSession, session_id)
    if session:
        session.last_action_at = datetime.utcnow()
    db.add(
        AuditLog(
            actor_id=int(admin_id),
            action="impersonation.request.allowed" if allowed else "impersonation.request.blocked",
            entity_type="user",
            entity_id=str(target_user_id),
            metadata_json={
                "method": request.method,
                "path": request.url.path,
                "read_only": bool(payload.get("impersonation_read_only")),
                "session_id": session_id,
            },
        )
    )
    db.commit()


def get_current_user(
    request: Request,
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    if credentials is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing bearer token")
    try:
        payload = decode_access_token(credentials.credentials)
        user_id = int(payload["sub"])
    except (KeyError, TypeError, ValueError):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid bearer token")

    is_impersonating = bool(payload.get("impersonation_session_id") and payload.get("impersonated_by"))
    if payload.get("impersonation_read_only") and request.method not in {"GET", "HEAD", "OPTIONS"}:
        audit_impersonation_request(db, request, payload, user_id, allowed=False)
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Impersonation mode is read-only")

    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    if is_impersonating:
        audit_impersonation_request(db, request, payload, user_id, allowed=True)
    setattr(user, "impersonated_by", payload.get("impersonated_by"))
    setattr(user, "impersonation_session_id", payload.get("impersonation_session_id"))
    setattr(user, "impersonation_read_only", bool(payload.get("impersonation_read_only")))
    return user


def require_role(*roles: UserRole) -> Callable:
    def dependency(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in roles:
            allowed = ", ".join(role.value for role in roles)
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Requires one of these roles: {allowed}",
            )
        return current_user

    return dependency
