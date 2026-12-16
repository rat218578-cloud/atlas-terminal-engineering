FROM node:22-alpine AS web-build
WORKDIR /web
COPY apps/web/package*.json ./
RUN npm ci
COPY apps/web/ ./
RUN npm run build

FROM python:3.12-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 TERMINAL_DB_PATH=/data/terminal.db
COPY pyproject.toml ./
COPY services/api/ ./services/api/
RUN pip install --no-cache-dir .
COPY --from=web-build /web/dist ./apps/web/dist
RUN mkdir -p /data
VOLUME ["/data"]
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--app-dir", "services/api", "--host", "0.0.0.0", "--port", "8000"]
