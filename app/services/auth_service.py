from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from datetime import datetime, timedelta
import logging

from app.models.user import User
from app.schemas.user import UserCreate, UserLogin
from app.core.security import PasswordHasher, TokenGenerator, JWTToken
from app.core.exception import LogicException, DBException
from app.services.email_service import EmailService

logger = logging.getLogger(__name__)


class EmailRegisteredException(LogicException):
    pass


class NoUserConfirmException(LogicException):
    pass


class LoginNoUserConfirmedException(LogicException):
    pass


class LoginEmailOrPasswordException(LogicException):
    pass


class AuthService:
    @staticmethod
    def register_user(db: Session, user_data: UserCreate):
        """Регистрация нового пользователя"""
        try:
            # Проверяем, есть ли пользователь
            existing_user = db.query(User).filter(User.email == user_data.email).first()

            if existing_user:
                if existing_user.is_active:
                    raise EmailRegisteredException(descr="Email already registered")
                else:
                    # Обновляем существующего неподтвержденного пользователя
                    user = existing_user
                    user.name = user_data.name
                    user.password = PasswordHasher.hash(user_data.password)
            else:
                # Создаем нового
                user = User(
                    name=user_data.name,
                    email=user_data.email,
                    password=PasswordHasher.hash(user_data.password),
                    is_active=False
                )
                db.add(user)

            # Генерируем ключ подтверждения
            token = TokenGenerator.generate_email_token()
            key_str = f"{user.email}:{token}"
            user.confirm_key = PasswordHasher.hash(key_str)
            user.confirm_sent_at = datetime.now()

            db.commit()
            db.refresh(user)

            # Отправляем email (передаем ТОКЕН, не хеш!)
            EmailService.send_verification_email(user.email, token)

            return user

        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"Database error in register_user: {e}")
            raise DBException(descr=f"Database error in register_user: {e}")

    @staticmethod
    def confirm_email(db: Session, token: str):
        """Подтверждение email"""
        try:
            # Ищем всех пользователей с незавершенным подтверждением
            users = db.query(User).filter(
                User.confirm_key.isnot(None),
                User.confirm_sent_at > datetime.now() - timedelta(hours=24)
            ).all()

            for user in users:
                key_str = f"{user.email}:{token}"
                if PasswordHasher.verify(key_str, user.confirm_key):
                    user.is_active = True
                    user.confirm_key = None
                    user.confirm_sent_at = None
                    db.commit()
                    break
            else:
                raise NoUserConfirmException(descr="Not found user for confirmation")

        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"Database error in confirm_email: {e}")
            raise DBException(descr=f"Database error in confirm_email: {e}")

    @staticmethod
    def login(db: Session, data: UserLogin):
        """Вход в систему"""
        try:
            user = db.query(User).filter(User.email == data.username).first()

            if not user or not PasswordHasher.verify(data.password, user.password):
                raise LoginEmailOrPasswordException(detail="Incorrect email or password")

            if not user.is_active:
                raise LoginNoUserConfirmedException(detail="Email not confirmed")
            token = JWTToken.create_access_token({"sub": user.email})
            return token

        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"Database error in login: {e}")
            raise DBException(descr=f"Database error in login: {e}")
