# API Specification

## Bank Backend (Port 8000)

### Base URL
```
http://localhost:8000
```

### Endpoints

#### Validate Bank Account
```http
POST /bank/validate
Content-Type: application/json

{
  "account_number": "50100012345678",
  "ifsc_code": "HDFC0001234",
  "holder_name": "Anuj Khatik"
}

Response:
{
  "valid": true,
  "holder_name": "Anuj Khatik",
  "bank_name": "HDFC Bank",
  "account_number": "50100012345678",
  "ifsc_code": "HDFC0001234"
}
```

#### Enroll Biometric
```http
POST /biometric/enroll
Content-Type: application/json

{
  "user_id": "user123",
  "account_number": "50100012345678",
  "face_embedding": [0.1, 0.2, ...],  // 512-dim array
  "metadata": {}
}

Response:
{
  "success": true,
  "template_id": "template-uuid",
  "message": "Biometric enrolled successfully"
}
```

#### Match Biometric
```http
POST /biometric/match
Content-Type: application/json

{
  "face_embedding": [0.1, 0.2, ...],  // 512-dim array
  "account_number": "50100012345678"  // optional
}

Response:
{
  "matched": true,
  "user_id": "user123",
  "account_number": "50100012345678",
  "confidence": 0.95,
  "message": "Face matched successfully"
}
```

#### Initiate Payment
```http
POST /payment/initiate
Content-Type: application/json

{
  "account_number": "50100012345678",
  "merchant_id": "MERCHANT001",
  "amount": 500.0,
  "payment_mode": "face_scan",
  "transaction_id": "TXN20240109123456"  // optional
}

Response:
{
  "success": true,
  "transaction_id": "TXN20240109123456",
  "new_balance": 49500.0,
  "message": "Payment processed successfully"
}
```

#### Get Balance
```http
GET /account/balance?account_number=50100012345678

Response:
{
  "account_number": "50100012345678",
  "balance": 49500.0,
  "currency": "INR"
}
```

## Wallet Backend (Port 8001)

### Base URL
```
http://localhost:8001
```

### Endpoints

#### Register
```http
POST /auth/register
Content-Type: application/json

{
  "phone_number": "+919876543210",
  "email": "user@example.com",
  "full_name": "User Name",
  "password": "password123"
}

Response:
{
  "success": true,
  "user_id": "user-uuid",
  "message": "User registered successfully"
}
```

#### Login
```http
POST /auth/login
Content-Type: application/json

{
  "phone_number": "+919876543210",
  "password": "password123"
}

Response:
{
  "access_token": "jwt-token",
  "token_type": "bearer",
  "user_id": "user-uuid",
  "full_name": "User Name"
}
```

#### Submit KYC
```http
POST /kyc/submit
Content-Type: multipart/form-data
Authorization: Bearer {token}

id_type: "AADHAAR"
id_number: "123456789012"
id_document: [file]
selfie: [file]

Response:
{
  "success": true,
  "kyc_id": "kyc-uuid",
  "status": "PENDING",
  "message": "KYC submitted successfully"
}
```

#### Link Bank
```http
POST /wallet/link-bank
Content-Type: application/json
Authorization: Bearer {token}

{
  "account_number": "50100012345678",
  "ifsc_code": "HDFC0001234",
  "holder_name": "Anuj Khatik"
}

Response:
{
  "success": true,
  "linked_bank_id": "linked-uuid",
  "holder_name": "Anuj Khatik",
  "bank_name": "HDFC Bank",
  "message": "Bank account linked successfully"
}
```

#### Get Linked Banks
```http
GET /wallet/linked-banks
Authorization: Bearer {token}

Response:
[
  {
    "linked_bank_id": "linked-uuid",
    "account_number": "50100012345678",
    "ifsc_code": "HDFC0001234",
    "holder_name": "Anuj Khatik",
    "bank_name": "HDFC Bank",
    "status": "ACTIVE"
  }
]
```

#### Get Transactions
```http
GET /wallet/transactions/view?limit=50
Authorization: Bearer {token}

Response:
[
  {
    "transaction_id": "TXN20240109123456",
    "amount": 500.0,
    "type": "DEBIT",
    "merchant_name": "Test Store",
    "payment_mode": "face_scan",
    "status": "SUCCESS",
    "timestamp": "2024-01-09T12:34:56"
  }
]
```

## POS Backend (Port 8002)

### Base URL
```
http://localhost:8002
```

### Endpoints

#### Register Device
```http
POST /pos/device/register
Content-Type: application/json

{
  "device_id": "device-uuid",
  "merchant_id": "MERCHANT001",
  "device_name": "POS Terminal 1",
  "device_type": "ANDROID"
}

Response:
{
  "success": true,
  "device_id": "device-uuid",
  "message": "Device registered successfully"
}
```

#### Get Payment Modes
```http
GET /pos/payment-modes

Response:
[
  {
    "mode_id": "mode-uuid",
    "mode_name": "Face Scan",
    "mode_code": "face_scan",
    "enabled": true
  },
  {
    "mode_id": "mode-uuid",
    "mode_name": "UPI",
    "mode_code": "upi",
    "enabled": true
  }
]
```

#### Process Face Scan Payment
```http
POST /pos/payment/process-face-scan
Content-Type: application/json

{
  "account_number": "50100012345678",
  "merchant_id": "MERCHANT001",
  "amount": 500.0,
  "face_embedding": [0.1, 0.2, ...]  // 512-dim array
}

Response:
{
  "success": true,
  "transaction_id": "TXN20240109123456",
  "message": "Payment processed successfully"
}
```

#### Cache Transaction
```http
POST /pos/transaction/cache
Content-Type: application/json

{
  "transaction_id": "TXN20240109123456",
  "merchant_id": "MERCHANT001",
  "amount": 500.0,
  "payment_mode": "face_scan",
  "status": "SUCCESS",
  "account_number": "50100012345678"
}

Response:
{
  "success": true,
  "cache_id": "cache-uuid",
  "message": "Transaction cached successfully"
}
```

#### Get Cached Transactions
```http
GET /pos/transactions/cached?merchant_id=MERCHANT001&limit=50

Response:
[
  {
    "cache_id": "cache-uuid",
    "transaction_id": "TXN20240109123456",
    "merchant_id": "MERCHANT001",
    "amount": 500.0,
    "payment_mode": "face_scan",
    "status": "SUCCESS",
    "timestamp": "2024-01-09T12:34:56"
  }
]
```

