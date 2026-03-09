from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
import logging

from app.core.exception import AppException
from app.schemas.user import PasswordResetRequest, PasswordResetConfirm
from app.core.database import get_db
from app.services.reset_password_service import ResetPasswordService

router = APIRouter(prefix="/password-reset", tags=["password-reset"])
logger = logging.getLogger(__name__)


@router.post("/password-reset/request")
def password_reset_request(data: PasswordResetRequest, db: Session = Depends(get_db)):
    """Запрос на сброс пароля."""
    try:
        return ResetPasswordService.reset_password(db, data)
    except AppException as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=e.info
        )

@router.post("/password-reset/confirm")
def password_reset_confirm(data: PasswordResetConfirm, db: Session = Depends(get_db)):
    """Подтверждение сброса пароля."""
    try:
        return ResetPasswordService.confirm_reset_password(db, data)
    except AppException as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=e.info
        )
