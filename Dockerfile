# API only. The React page is hosted separately (see docs/DEV-GUIDE.md).
FROM python:3.12-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 RESOLVE_DB=/tmp/traces.db
RUN pip install --no-cache-dir fastapi==0.168.0 uvicorn==0.56.0
COPY resolve ./resolve
COPY data ./data
COPY prompts ./prompts
COPY config.json ./
EXPOSE 8000
CMD ["sh", "-c", "uvicorn resolve.api:app --host 0.0.0.0 --port ${PORT:-8000}"]
