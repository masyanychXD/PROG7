# Используем многоступенчатую сборку
FROM python:3.9-slim as builder

WORKDIR /app

# Копируем все сервисы
COPY currency_rates/ ./currency_rates/
COPY conversion/ ./conversion/
COPY analytics/ ./analytics/

# Устанавливаем зависимости для всех сервисов
RUN pip install --no-cache-dir \
    flask \
    flask-cors \
    yfinance \
    pandas \
    matplotlib \
    requests \
    gunicorn

# Финальный образ
FROM python:3.9-slim

WORKDIR /app

# Копируем установленные пакеты
COPY --from=builder /usr/local/lib/python3.9/site-packages/ /usr/local/lib/python3.9/site-packages/
COPY --from=builder /app/ /app/

# Создаем пользователя для безопасности
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# Экспортируем порты
EXPOSE 5000 5001 5002

# Запускаем все сервисы через supervisord
CMD ["sh", "-c", "gunicorn -w 4 -b 0.0.0.0:5000 currency_rates.app:app & \
                  gunicorn -w 4 -b 0.0.0.0:5001 conversion.app:app & \
                  gunicorn -w 4 -b 0.0.0.0:5002 analytics.app:app & \
                  wait"]