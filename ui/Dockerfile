# ============================================================
# Agency AQ Test Automation Portal - Dockerfile
# Production-ready container image for cloud or internal hosting.
# ============================================================

FROM python:3.13-slim

# Prevent Python from writing .pyc and enable unbuffered logging
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV HOST=0.0.0.0
ENV PORT=8080

WORKDIR /app

# Install system dependencies & Google Chrome prerequisites
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    wget \
    gnupg \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Install uv for fast dependency management
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv

# Copy dependency files first for layer caching
COPY pyproject.toml uv.lock ./

# Install project dependencies
RUN uv sync --frozen --no-cache

# Install Playwright and Google Chrome system dependencies
RUN uv run playwright install --with-deps chrome

# Copy project code into container
COPY . .

# Expose web server port
EXPOSE 8080

# Launch UI Portal
CMD ["uv", "run", "python", "-m", "ui.app"]
