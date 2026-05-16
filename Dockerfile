FROM python:3.12-slim

# Отключаем лишнее
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app/src

WORKDIR /app

# Устанавливаем uv
RUN pip install --no-cache-dir uv

# Сначала зависимости (для кеша docker layers)
COPY pyproject.toml uv.lock* ./

# Устанавливаем зависимости проекта
RUN uv pip install --system .

# Копируем исходники
COPY src ./src

# Создаем output и пользователя
RUN mkdir -p /app/output && \
    useradd -m -u 1000 appuser && \
    chown -R appuser:appuser /app

USER appuser

# Запуск приложения
CMD ["python", "-m", "currency_exchanger.main"]