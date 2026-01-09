# Quick Start Guide

## 🚀 Fast Setup (5 minutes)

### 1. Start Databases

```bash
cd infra
docker-compose up -d
```

Wait for databases to be ready (~30 seconds).

### 2. Initialize Databases

```bash
# Terminal 1 - Bank Backend
cd bank-backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python init_db.py

# Terminal 2 - Wallet Backend
cd wallet-backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python init_db.py

# Terminal 3 - POS Backend
cd pos-backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python init_db.py
```

### 3. Start Backends

```bash
# Terminal 1
cd bank-backend
source venv/bin/activate
uvicorn main:app --reload --port 8000

# Terminal 2
cd wallet-backend
source venv/bin/activate
uvicorn main:app --reload --port 8001

# Terminal 3
cd pos-backend
source venv/bin/activate
uvicorn main:app --reload --port 8002
```

### 4. Test Hardcoded Account

```bash
curl -X POST http://localhost:8000/bank/validate \
  -H "Content-Type: application/json" \
  -d '{
    "account_number": "50100012345678",
    "ifsc_code": "HDFC0001234",
    "holder_name": "Anuj Khatik"
  }'
```

Expected: `{"valid": true, "holder_name": "Anuj Khatik", ...}`

### 5. Run Mobile Apps

**Wallet App (Flutter):**
```bash
cd wallet-app
flutter pub get
flutter run
```

**POS App (Android):**
- Open `pos-app` in Android Studio
- Run on device/emulator

## ✅ Verification Checklist

- [ ] All 3 databases running (ports 5432, 5433, 5434)
- [ ] Bank Backend responding on http://localhost:8000
- [ ] Wallet Backend responding on http://localhost:8001
- [ ] POS Backend responding on http://localhost:8002
- [ ] Hardcoded account "Anuj Khatik" validated successfully
- [ ] Wallet App launches
- [ ] POS App launches

## 🎯 Test Flow

1. **Register User** (Wallet App)
   - Phone: +919876543210
   - Email: test@example.com
   - Name: Test User

2. **Submit KYC** (Wallet App)
   - Upload ID document
   - Upload selfie

3. **Enroll Face** (Wallet App)
   - Position face in frame
   - Capture embedding

4. **Link Bank** (Wallet App)
   - Account: 50100012345678
   - IFSC: HDFC0001234
   - Name: Anuj Khatik

5. **Process Payment** (POS App)
   - Enter amount: 500
   - Select: Face Scan
   - Complete challenge: Blink twice
   - Payment processed!

## 📝 Notes

- Hardcoded account balance: ₹50,000
- All backends use default ports (8000, 8001, 8002)
- Databases use default PostgreSQL credentials
- For production, change all default credentials!

## 🐛 Troubleshooting

**Port already in use:**
- Change port in `main.py` or use `--port` flag

**Database connection failed:**
- Check PostgreSQL is running
- Verify credentials in `.env` or environment variables

**FAISS installation issues:**
- Use `faiss-cpu` for CPU-only systems
- On M1 Mac: may need to compile from source

**MediaPipe issues:**
- Ensure Android SDK is properly configured
- Check camera permissions

## 📚 Next Steps

- Read `docs/ARCHITECTURE.md` for system design
- Read `docs/API_SPECIFICATION.md` for API details
- Read `docs/SETUP_GUIDE.md` for detailed setup

