# app/services/auth/Dockerfile
FROM python:3.12-slim

# Устанавливаем зависимости
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

# Копируем код приложения
COPY . /app

# Устанавливаем рабочую директорию
WORKDIR /app

# Устанавливаем переменные окружения
ENV DATABASE_URL=postgresql://postgres:0078927necid89@db:5432/bioba
ENV SECRET_KEY=bioba
ENV ALGORITHM=HS256
ENV ACCESS_TOKEN_EXPIRE_MINUTES=30

# Запускаем приложение
CMD ["uvicorn", "app.services.auth.main:app", "--host", "0.0.0.0", "--port", "8001"]