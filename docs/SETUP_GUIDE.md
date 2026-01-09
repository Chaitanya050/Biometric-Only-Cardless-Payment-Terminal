# Setup Guide

## Prerequisites

- Python 3.9+
- PostgreSQL 14+
- Docker & Docker Compose
- Flutter SDK (for Wallet App)
- Android Studio (for POS App)
- Node.js (optional, for tooling)

## Step 1: Database Setup

### Option A: Using Docker Compose (Recommended)

```bash
cd infra
docker-compose up -d
```

This will start:
- Bank DB on port 5432
- Wallet DB on port 5433
- POS DB on port 5434

### Option B: Manual PostgreSQL Setup

Create three databases:
```sql
CREATE DATABASE bank_db;
CREATE DATABASE wallet_db;
CREATE DATABASE pos_db;
```

## Step 2: Backend Setup

### Bank Backend

```bash
cd bank-backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Set environment variable
export BANK_DB_URL=postgresql://postgres:postgres@localhost:5432/bank_db

# Initialize database
python init_db.py

# Run server
uvicorn main:app --reload --port 8000
```

### Wallet Backend

```bash
cd wallet-backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Set environment variables
export WALLET_DB_URL=postgresql://postgres:postgres@localhost:5433/wallet_db
export BANK_BACKEND_URL=http://localhost:8000

# Initialize database
python init_db.py

# Run server
uvicorn main:app --reload --port 8001
```

### POS Backend

```bash
cd pos-backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Set environment variables
export POS_DB_URL=postgresql://postgres:postgres@localhost:5434/pos_db
export BANK_BACKEND_URL=http://localhost:8000

# Initialize database
python init_db.py

# Run server
uvicorn main:app --reload --port 8002
```

## Step 3: Mobile Apps Setup

### Wallet App (Flutter)

```bash
cd wallet-app
flutter pub get
flutter run
```

### POS App (Android)

1. Open `pos-app` in Android Studio
2. Sync Gradle
3. Run on Android device/emulator

## Step 4: Testing

### Test Bank Account Validation

```bash
curl -X POST http://localhost:8000/bank/validate \
  -H "Content-Type: application/json" \
  -d '{
    "account_number": "50100012345678",
    "ifsc_code": "HDFC0001234",
    "holder_name": "Anuj Khatik"
  }'
```

Expected response:
```json
{
  "valid": true,
  "holder_name": "Anuj Khatik",
  "bank_name": "HDFC Bank"
}
```

### Test User Registration

```bash
curl -X POST http://localhost:8001/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "phone_number": "+919876543210",
    "email": "test@example.com",
    "full_name": "Test User",
    "password": "password123"
  }'
```

## Troubleshooting

### Database Connection Issues

- Ensure PostgreSQL is running
- Check database credentials
- Verify ports are not blocked

### Port Conflicts

- Bank Backend: Change port in `main.py` or use `--port` flag
- Wallet Backend: Change port in `main.py`
- POS Backend: Change port in `main.py`

### Missing Dependencies

- Ensure all Python packages are installed
- For FAISS, use `faiss-cpu` (CPU version) or `faiss-gpu` (GPU version)
- MediaPipe requires specific system dependencies

## Production Deployment

For production:

1. Use environment variables for all secrets
2. Enable HTTPS/TLS
3. Use production-grade databases
4. Implement proper logging and monitoring
5. Set up AWS Nitro Enclaves for biometric security
6. Configure proper firewall rules
7. Use container orchestration (Kubernetes)

