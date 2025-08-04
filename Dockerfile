# 1. Build stage
FROM python:3.11-slim AS builder
WORKDIR /install

# Install build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends gcc

# Copy and install Python deps
COPY requirements.txt .
RUN pip install --prefix=/install -r requirements.txt

# 2. Final runtime stage
FROM python:3.11-slim
WORKDIR /app

# Define a non-root user
RUN useradd --create-home appuser
USER appuser

# Copy installed packages
COPY --from=builder /install /usr/local

# Copy app code
COPY --chown=appuser:appuser app/ ./app/

# Expose and healthcheck
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s \
  CMD curl --fail http://localhost:8000/health || exit 1

ENV PYTHONPATH=/app

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
