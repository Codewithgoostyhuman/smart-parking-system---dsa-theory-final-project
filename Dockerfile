# Dockerfile
# Multi-stage build for Smart Parking System

# Stage 1: Build stage
FROM python:3.11-slim as builder

WORKDIR /app

# Install build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir --user -r requirements.txt

# Stage 2: Runtime stage
FROM python:3.11-slim

WORKDIR /app

# Create non-root user
RUN useradd -m -u 1000 parkinguser && \
    mkdir -p /app/data && \
    chown -R parkinguser:parkinguser /app

# Copy Python dependencies from builder
COPY --from=builder /root/.local /home/parkinguser/.local

# Copy application code
COPY --chown=parkinguser:parkinguser . .

# Switch to non-root user
USER parkinguser

# Update PATH
ENV PATH=/home/parkinguser/.local/bin:$PATH

# Environment variables
ENV FLASK_ENV=production \
    PYTHONUNBUFFERED=1 \
    PORT=8000

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')" || exit 1

# Run with Gunicorn
CMD ["gunicorn", "-c", "gunicorn_config.py", "app:app"]