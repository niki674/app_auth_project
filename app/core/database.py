from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

# Создаем подключение к БД
engine = create_engine(settings.DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Базовый класс для моделей
Base = declarative_base()


def init_db():
    """Создание таблиц в базе данных. Должна вызываться при старте приложения."""
    try:
        # Импортируем ВСЕ модели, которые должны быть созданы.
        # Это нужно, чтобы они зарегистрировались в Base.metadata.
        from app.models.user import User  # Убедись, что путь к модели правильный!

        logger.info("Создание таблиц в базе данных...")
        # Base.metadata.create_all безопасно создает только отсутствующие таблицы
        Base.metadata.create_all(bind=engine)
        logger.info("✅ Таблицы успешно созданы или уже существовали.")
    except Exception as e:
        logger.error(f"❌ Ошибка создания таблиц: {e}")
        # В зависимости от логики приложения, можно либо пробросить исключение,
        # либо позволить приложению запуститься, но запросы к БД будут падать.
        raise  # Пробросим исключение, чтобы приложение явно упало при ошибке создания таблиц


def get_db():
    """Функция для получения сессии БД в роутерах"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
