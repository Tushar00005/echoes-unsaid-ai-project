"""
Writes audit log entries. Deliberately never logs raw conversation content —
only action metadata — per the privacy requirements.
"""
from typing import Optional
from sqlalchemy.orm import Session

from app.models.audit import AuditLog


class AuditService:
    @staticmethod
    def log(db: Session, user_id: Optional[int], action: str, status: str, details: str = ""):
        db.add(AuditLog(user_id=user_id, action=action, status=status, details=details[:2000]))
        db.commit()
