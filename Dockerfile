FROM python:3.11-slim

WORKDIR /app

# System deps (minimal)
RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
  && rm -rf /var/lib/apt/lists/*

COPY env/requirements.txt /app/env/requirements.txt
RUN pip install --no-cache-dir -r /app/env/requirements.txt

COPY . /app

# Default command shows help
CMD ["python", "scripts/run_suite.py", "--help"]
