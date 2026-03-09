from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from datetime import datetime, timedelta
import logging

from app.models.user import User
from app.schemas.user import PasswordResetRequest, PasswordResetConfirm
from app.core.security import PasswordHasher, TokenGenerator
from app.core.exception import LogicException, DBException
from app.services.email_service import EmailService

logger = logging.getLogger(__name__)


class ResetNoUserConfirmedException(LogicException):
    pass


class NoUserResetConfirmException(LogicException):
    pass


class ResetPasswordService:
    @staticmethod
    def reset_password(db: Session, data: PasswordResetRequest):
        """Отправляет на email письмо с токеном для сброса."""
        logger.info(f"📧 Запрос сброса пароля: {data.email}")

        try:
            # Ищем пользователя
            user = db.query(User).filter(User.email == data.email).first()

            if not user:
                # Для безопасности не говорим, что пользователь не найден
                logger.info(f"Пользователь {data.email} не найден, но отправляем 'успех'")
                return {"message": "Если email существует, инструкции отправлены"}

            if not user.is_active:
                raise ResetNoUserConfirmedException(detail="Email not confirmed")

            # Генерируем токен для сброса пароля
            token = TokenGenerator.generate_reset_token()
            key_str = f"{user.email}:{token}"
            user.pass_reset_key = PasswordHasher.hash(key_str)
            user.pass_reset_at = datetime.now()

            db.commit()

            # Отправляем письмо
            EmailService.send_password_reset_email(user.email, token)

            return {"message": "Если email существует, инструкции отправлены"}

        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"Database error in confirm_email: {e}")
            raise DBException(descr=f"Database error in confirm_email: {e}")

    @staticmethod
    def confirm_reset_password(db: Session, data: PasswordResetConfirm):
        logger.info(f"📝 Подтверждение сброса пароля")

        try:
            # Ищем всех пользователей с незавершенным сбросом пароля (токен действителен 1 час)
            users = db.query(User).filter(
                User.pass_reset_key.isnot(None),
                User.pass_reset_at > datetime.now() - timedelta(hours=1)
            ).all()

            # Проверяем каждого пользователя
            for user in users:
                key_str = f"{user.email}:{data.token}"
                if PasswordHasher.verify(key_str, user.pass_reset_key):
                    # Токен верный - меняем пароль
                    user.password = PasswordHasher.hash(data.new_password)
                    user.pass_reset_key = None
                    user.pass_reset_at = None
                    db.commit()

                    logger.info(f"✅ Пароль успешно изменен для {user.email}")
                    return {"message": "Password successfully reset"}

            # Если ни один пользователь не подошел
            raise NoUserResetConfirmException(detail="Invalid or expired token")

        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"Database error in confirm_email: {e}")
            raise DBException(descr=f"Database error in confirm_email: {e}")
