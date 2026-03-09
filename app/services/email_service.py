import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import logging
from app.core.config import settings

logger = logging.getLogger(__name__)


class EmailService:
    @staticmethod
    def send_email(to_email: str, subject: str, body: str) -> bool:
        """Отправка email через Яндекс"""
        if not settings.YANDEX_LOGIN or not settings.YANDEX_PASSWORD:
            logger.error("Email not configured")
            return False

        try:
            msg = MIMEMultipart()
            msg['From'] = settings.YANDEX_LOGIN
            msg['To'] = to_email
            msg['Subject'] = subject
            msg.attach(MIMEText(body, 'html', 'utf-8'))

            server = smtplib.SMTP_SSL(
                settings.YANDEX_SMTP_SERVER,
                settings.YANDEX_SMTP_PORT
            )
            server.login(settings.YANDEX_LOGIN, settings.YANDEX_PASSWORD)
            server.send_message(msg)
            server.quit()

            logger.info(f"Email sent to {to_email}")
            return True

        except Exception as e:
            logger.error(f"Email error: {e}")
            return False

    @staticmethod
    def send_verification_email(to_email: str, token: str):
        """Письмо с подтверждением"""
        subject = "Подтверждение регистрации"
        confirm_link = f"{settings.BASE_URL}/auth/confirm-email?token={token}"

        body = f"""
        <html>
            <body>
                <h2>Подтверждение email</h2>
                <p>Для подтверждения нажмите:</p>
                <p><a href="{confirm_link}">Подтвердить</a></p>
                <p>Токен: {token}</p>
            </body>
        </html>
        """

        return EmailService.send_email(to_email, subject, body)

    @staticmethod
    def send_password_reset_email(to_email: str, token: str):
        """Письмо с подтверждением сброса пароля"""
        subject = "Подтверждение сброса пароля"
        confirm_link = f"{settings.BASE_URL}/auth/password-reset/confirm?token={token}"

        body = f"""
        <html>
            <body>
                <h2>Подтверждение сброса пароля</h2>
                <p>Для подтверждения нажмите:</p>
                <p><a href="{confirm_link}">Подтвердить</a></p>
                <p>Токен: {token}</p>
            </body>
        </html>
        """

        return EmailService.send_email(to_email, subject, body)
