# System Architecture

## High-Level Architecture

```
┌─────────────────┐         ┌─────────────────┐
│   Wallet App    │         │     POS App     │
│    (Flutter)    │         │   (Android)     │
└────────┬────────┘         └────────┬────────┘
         │                            │
         │ REST APIs                   │ REST APIs
         │                            │
         ▼                            ▼
┌─────────────────────────────────────────────┐
│         Wallet Backend (Port 8001)          │
│  - User Registration                        │
│  - KYC Management                           │
│  - Bank Linking                             │
│  - Transaction Views                        │
└────────┬────────────────────────────────────┘
         │
         │ HTTP Calls
         │
         ▼
┌─────────────────────────────────────────────┐
│         Bank Backend (Port 8000)            │
│  - Biometric Matching (FAISS)              │
│  - Payment Processing                       │
│  - Account Management                       │
│  - Hardcoded: "Anuj Khatik" account        │
└────────┬────────────────────────────────────┘
         │
         │ HTTP Calls
         │
         ▼
┌─────────────────────────────────────────────┐
│         POS Backend (Port 8002)              │
│  - Device Management                        │
│  - Payment Mode Configuration               │
│  - Transaction Caching                      │
└─────────────────────────────────────────────┘
         │
         │
         ▼
┌─────────────────────────────────────────────┐
│              Databases                      │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐ │
│  │ Wallet DB│  │  Bank DB │  │  POS DB  │ │
│  │ Port 5433│  │ Port 5432│  │ Port 5434│ │
│  └──────────┘  └──────────┘  └──────────┘ │
└─────────────────────────────────────────────┘
```

## Database Architecture

### Bank Database (Master Truth)
- **Purpose**: Stores all banking operations and biometric templates
- **Tables**:
  - `bank_users`: User accounts linked to bank
  - `bank_accounts`: Bank account details (includes hardcoded "Anuj Khatik")
  - `bank_biometric_templates`: Encrypted face embeddings
  - `bank_transactions`: All payment transactions
  - `bank_merchants`: Merchant settlement accounts

### Wallet Database
- **Purpose**: User enrollment, KYC, linked banks, transaction views
- **Tables**:
  - `wallet_users`: Wallet app users
  - `wallet_kyc`: KYC documents and status
  - `wallet_linked_banks`: Linked bank accounts
  - `wallet_tx_view`: Read-only transaction views
  - `wallet_devices`: Registered devices
  - `wallet_notifications`: User notifications

### POS Database
- **Purpose**: Merchant operations and transaction caching
- **Tables**:
  - `pos_merchants`: Merchant information
  - `pos_devices`: Registered POS devices
  - `pos_payment_modes`: Available payment modes
  - `pos_transactions_cache`: Cached transaction history
  - `pos_settings`: Merchant settings

## Payment Flow

### Face Scan Payment Flow

```
1. POS App → Enter Amount
2. POS App → Select "Face Scan"
3. POS App → Start Camera Preview
4. POS App → Display Behavioral Challenge ("Blink twice")
5. POS App → Detect Blink (MediaPipe)
6. POS App → Extract Face Embedding
7. POS App → POST /pos/payment/process-face-scan
8. POS Backend → POST /biometric/match (Bank Backend)
9. Bank Backend → FAISS Search → Match Found
10. Bank Backend → POST /payment/initiate
11. Bank Backend → Debit User Account
12. Bank Backend → Credit Merchant Account
13. POS Backend → Cache Transaction
14. POS App → Display Success
15. Wallet App → Sync Transaction View
```

## Biometric Matching

### FAISS Index
- **Type**: IndexFlatL2 (L2 distance)
- **Dimension**: 512 (face embedding size)
- **Normalization**: L2 normalized vectors
- **Threshold**: 0.7 similarity

### Behavioral Liveness
- **Blink Detection**: Eye Aspect Ratio (EAR) using MediaPipe Face Mesh
- **Head Turn**: Yaw angle estimation
- **Challenge Types**:
  - Blink twice
  - Turn head left
  - Turn head right

## Security

### Prototype Level
- HTTPS/TLS
- JWT authentication
- AES-256 encryption for biometric data
- Password hashing (bcrypt)

### Production Requirements
- AWS Nitro Enclaves
- HSM/TEE integration
- Enhanced biometric security
- Real-time fraud detection
- Multi-factor authentication

## Hardcoded Test Data

### Bank Account
```
Account Number: 50100012345678
IFSC Code: HDFC0001234
Holder Name: Anuj Khatik
Bank Name: HDFC Bank
Balance: 50000.00
Status: ACTIVE
```

This account is automatically created when Bank DB is initialized.

