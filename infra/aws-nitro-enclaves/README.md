# AWS Nitro Enclaves Configuration

This directory contains configuration for deploying biometric processing in AWS Nitro Enclaves for enhanced security.

## Overview

AWS Nitro Enclaves provide an isolated execution environment for processing sensitive biometric data. This ensures that:
- Biometric templates are never exposed to the host system
- Face matching happens in an isolated, tamper-proof environment
- Encryption keys are protected within the enclave

## Architecture

```
┌─────────────────────────────────────────┐
│         Bank Backend (Host)            │
│  - API Gateway                          │
│  - Request Routing                     │
└──────────────┬──────────────────────────┘
               │ VSOCK
               │
┌──────────────▼──────────────────────────┐
│      Nitro Enclave                      │
│  - Biometric Matching (FAISS)          │
│  - Template Storage (Encrypted)        │
│  - Key Management                       │
└─────────────────────────────────────────┘
```

## Setup Instructions

### 1. Prerequisites

- AWS EC2 instance with Nitro Enclaves support
- AWS KMS for key management
- Docker installed on EC2 instance
- Nitro CLI tools

### 2. Build Enclave Image

```bash
cd infra/aws-nitro-enclaves
docker build -t biometric-enclave:latest .
nitro-cli build-enclave --docker-uri biometric-enclave:latest --output-file biometric-enclave.eif
```

### 3. Run Enclave

```bash
nitro-cli run-enclave \
  --cpu-count 2 \
  --memory 2048 \
  --eif-path biometric-enclave.eif \
  --enclave-cid 16
```

### 4. Configure VSOCK Communication

The host application communicates with the enclave via VSOCK on CID 16.

## Security Features

- **Isolated Execution**: Enclave runs in isolated memory space
- **Attestation**: Verify enclave identity before trust
- **Encrypted Storage**: All biometric data encrypted at rest
- **Key Protection**: Keys never leave the enclave

## Integration

Update `bank-backend/main.py` to use enclave client:

```python
from enclave_client import EnclaveBiometricClient

# Initialize enclave client
enclave_client = EnclaveBiometricClient(
    enclave_cid=16,
    kms_key_id="arn:aws:kms:..."
)

# Use enclave for biometric operations
result = enclave_client.match_face(embedding)
```

## Production Checklist

- [ ] Configure KMS key policies
- [ ] Set up IAM roles for enclave
- [ ] Enable CloudWatch logging
- [ ] Configure VPC endpoints
- [ ] Set up monitoring and alerts
- [ ] Perform security audit
- [ ] Test failover scenarios

