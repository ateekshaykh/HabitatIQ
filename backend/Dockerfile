FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/ .

# Collect the static files WhiteNoise serves. Debug mode only skips the production-only secret key check here.
RUN DJANGO_DEBUG=True python manage.py collectstatic --noinput

RUN useradd --system --create-home app && chown -R app /app
USER app

EXPOSE 8000

# Production server. docker-compose overrides this with runserver for local development.
CMD ["gunicorn", "habitatiq.wsgi", "--bind", "0.0.0.0:8000", "--workers", "4", "--timeout", "120"]
