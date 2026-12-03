# One image: builds the React app, then runs Django (API + terminal + React build).

FROM node:22-alpine AS front
WORKDIR /app/frontend
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
COPY docs/fixtures /app/docs/fixtures
RUN npm run build

FROM python:3.13-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/ backend/
COPY docs/ docs/
COPY --from=front /app/frontend/dist frontend/dist
WORKDIR /app/backend
RUN SECRET_KEY=build python manage.py collectstatic --noinput
CMD python manage.py migrate --noinput && \
    gunicorn config.wsgi --bind 0.0.0.0:${PORT:-8000} --workers 3 --timeout 30
