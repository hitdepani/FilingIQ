FROM python:3.12-slim

WORKDIR /app

RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir --retries 5 --default-timeout=1000 -r requirements.txt

COPY config.py .
COPY src/ ./src/
COPY db/ ./db/
COPY frontend/ ./frontend/

# Pre-download embedding models during build

EXPOSE 8080

CMD ["sh", "-c", "python -m uvicorn src.api:app --host 0.0.0.0 --port ${PORT:-8080}"]
