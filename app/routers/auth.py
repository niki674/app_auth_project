from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
import logging

from app.core.exception import AppException
from app.schemas.user import (
    UserCreate, UserResponse, UserLogin,
    Token, EmailConfirm)
from app.core.database import get_db
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["authentication"])
logger = logging.getLogger(__name__)


@router.post("/register", response_model=UserResponse)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """Регистрация нового пользователя"""
    try:
        return AuthService.register_user(db, user_data)
    except AppException as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=e.info
        )



@router.post("/confirm-email")
def confirm_email(data: EmailConfirm, db: Session = Depends(get_db)):
    """Подтверждение email"""
    try:
        AuthService.confirm_email(db, data.token)
        return {"message": "Email confirmed"}
    except AppException as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=e.info
        )


@router.post("/login", response_model=Token)
def login(data: UserLogin = Depends(), db: Session = Depends(get_db)):
    """Вход в систему"""
    try:
        token = AuthService.login(db, data)
        return {"access_token": token, "token_type": "bearer"}
    except AppException as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=e.info
        )
