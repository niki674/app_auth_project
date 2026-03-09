from passlib.context import CryptContext
from datetime import datetime, timedelta
from jose import jwt
import secrets
import string
from fastapi.security import OAuth2PasswordBearer
from app.core.config import settings

# Контекст для bcrypt
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Схема OAuth2 для получения токена из запроса
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


class PasswordHasher:
    """Утилиты для хеширования и проверки паролей"""

    @staticmethod
    def hash(password: str) -> str:
        return pwd_context.hash(password)

    @staticmethod
    def verify(plain: str, hashed: str) -> bool:
        return pwd_context.verify(plain, hashed)


class TokenGenerator:
    """Генерация безопасных токенов для email и сброса пароля"""

    @staticmethod
    def generate_email_token(length: int = 32) -> str:
        alphabet = string.ascii_letters + string.digits
        return ''.join(secrets.choice(alphabet) for _ in range(length))

    @staticmethod
    def generate_reset_token(length: int = 48) -> str:
        """Более длинный токен для сброса пароля"""
        alphabet = string.ascii_letters + string.digits + "_-"
        return ''.join(secrets.choice(alphabet) for _ in range(length))


class JWTToken:
    """Создание и проверка JWT токена"""

    @staticmethod
    def create_access_token(data: dict) -> str:
        """Создание JWT токена"""
        to_encode = data.copy()
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        to_encode.update({"exp": expire})
        return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

    @staticmethod
    def verify_token(token: str) -> str:
        """Проверка JWT токена и возврат email"""
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload.get("sub")
