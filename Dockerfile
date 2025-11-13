# ===========================
# WHO Data Pipeline Container
# ===========================

FROM python:3.10-slim

# Set working directory
WORKDIR /app

# Copy all project files
COPY . /app

# Install dependencies
RUN pip install --no-cache-dir pandas requests sqlalchemy sqlite-utils nbconvert jupyter

# Environment variables
ENV PYTHONUNBUFFERED=1 \
    WHO_REGION_FILTER=AFR \
    WHO_MAX_WORKERS=3

# Default command (runs orchestrator)
CMD ["python", "pipeline/orchestrator.py"]
