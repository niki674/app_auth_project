from sqlalchemy import Column, Integer, String, DateTime, Boolean
from datetime import datetime
from app.core.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password = Column(String, nullable=False)
    is_active = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.now)

    # Для подтверждения email
    confirm_key = Column(String, index=True)
    confirm_sent_at = Column(DateTime)

    # Для сброса пароля
    pass_reset_key = Column(String, index=True)
    pass_reset_at = Column(DateTime)
