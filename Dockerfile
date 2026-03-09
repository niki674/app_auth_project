# Базовый образ Python
FROM python:3.11-slim

# Отключаем буферизацию вывода (чтобы логи сразу появлялись)
ENV PYTHONUNBUFFERED=1

# Устанавливаем рабочую директорию
WORKDIR /app

# Копируем файл с зависимостями
COPY requirements.txt .

# Устанавливаем зависимости
RUN pip install --no-cache-dir -r requirements.txt

# Копируем весь код приложения
COPY ./app /app/app
COPY ./wait-for-db.py /app/

# Создаем пользователя без root прав (безопасность)
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# Запускаем приложение через скрипт ожидания БД
CMD ["python", "wait-for-db.py"]
