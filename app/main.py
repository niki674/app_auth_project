from fastapi import FastAPI
from app.routers import auth, reset_password, users
from app.core.database import init_db
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

logger.info("⏳ Запуск инициализации базы данных...")
try:
    init_db()
    logger.info("✅ Инициализация базы данных завершена.")
except Exception as e:
    logger.critical(f"❌ КРИТИЧЕСКАЯ ОШИБКА: Не удалось инициализировать базу данных. Приложение остановлено. {e}")
    # Выходим, так как без базы данных приложение бесполезно
    import sys
    sys.exit(1)


# Создаем приложение FastAPI
app = FastAPI(
    title="Auth API",
    description="API с регистрацией и подтверждением email",
    version="1.0.0",
    docs_url="/docs"
)

# Подключаем роутеры
app.include_router(auth.router)
app.include_router(reset_password.router)
app.include_router(users.router)

