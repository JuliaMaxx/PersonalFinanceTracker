FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN sh -n start-render.sh && python manage.py collectstatic --noinput && useradd --uid 10001 --create-home app
USER 10001
EXPOSE 8000
CMD ["sh", "-c", "exec gunicorn personal_finance_tracker.wsgi:application --bind 0.0.0.0:${PORT:-8000} --workers 2 --access-logfile - --graceful-timeout 25"]
