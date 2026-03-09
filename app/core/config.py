from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()


class Settings(BaseSettings):
    # База данных
    DATABASE_URL: str

    # Безопасность
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # URL приложения
    BASE_URL: str

    # Email (Яндекс)
    YANDEX_LOGIN: str = ""
    YANDEX_PASSWORD: str = ""
    YANDEX_SMTP_SERVER: str = "smtp.yandex.com"
    YANDEX_SMTP_PORT: int = 465

    class Config:
        env_file = ".env"


settings = Settings()
