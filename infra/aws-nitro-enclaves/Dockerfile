FROM python:3.9-slim

WORKDIR /app

# Install dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY enclave_app.py .
COPY biometric_service.py .

# Expose VSOCK port
EXPOSE 5000

# Run enclave application
CMD ["python", "enclave_app.py"]

