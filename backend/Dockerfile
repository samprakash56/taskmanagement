
# Use Python base image
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install uv
RUN pip install --no-cache-dir uv

# Copy dependency files
COPY pyproject.toml uv.lock ./

# Install project dependencies
RUN uv sync --frozen --no-dev --no-install-project

# Copy application source code
COPY src ./src
COPY alembic.ini ./
COPY alembic ./alembic

# Add src to Python path
ENV PYTHONPATH=/app/src

# Expose FastAPI port
EXPOSE 8000

# Start FastAPI application
CMD ["uv", "run", "--no-sync", "uvicorn", "taskmanagement.app:app", "--host", "0.0.0.0", "--port", "8000"]
