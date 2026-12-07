FROM node:22-alpine AS frontend
WORKDIR /build
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build
FROM python:3.11-slim
WORKDIR /app
COPY backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/ ./backend/
COPY alembic.ini .
COPY --from=frontend /build/dist ./frontend/dist
RUN useradd --create-home appuser && mkdir uploads && chown appuser:appuser uploads
USER appuser
EXPOSE 8000
CMD ["sh", "-c", "alembic upgrade head && python -m backend.bootstrap --from-env && exec python -m uvicorn backend.main:app --host 0.0.0.0 --port ${PORT:-8000} --proxy-headers --forwarded-allow-ips='*'"]
