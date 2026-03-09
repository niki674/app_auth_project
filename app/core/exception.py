class AppException(Exception):
    """Базовый класс для исключений приложения"""
    def __init__(self, **kwargs):
        self.info = kwargs


class LogicException(AppException):
    """Базовый класс для логических исключений"""
    pass


class DBException(AppException):
    """Базовый класс для исключений БД"""
    pass
