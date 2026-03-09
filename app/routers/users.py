from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from jose import JWTError

from app.schemas.user import UserResponse
from app.core.database import get_db
from app.core.security import JWTToken, oauth2_scheme
from app.models.user import User

router = APIRouter(prefix="/user", tags=["user"])


@router.post("/profile", response_model=UserResponse)
def get_profile(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    """Получение профиля пользователя"""
    try:
        email = JWTToken.verify_token(token)
        user = db.query(User).filter(User.email == email).first()

        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        return user

    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )
