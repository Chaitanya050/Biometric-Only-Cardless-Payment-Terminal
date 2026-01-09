# Environment Configuration Guide

## Quick Setup

### 1. Create Environment File

```bash
# Copy example file
cp .env.example .env

# Or use the setup script
bash scripts/setup_environment.sh
```

### 2. Generate Secure Secrets

```bash
# Generate JWT secrets
python -c "import secrets; print('JWT_SECRET=' + secrets.token_urlsafe(32))"
python -c "import secrets; print('WALLET_JWT_SECRET=' + secrets.token_urlsafe(32))"
python -c "import secrets; print('POS_JWT_SECRET=' + secrets.token_urlsafe(32))"
```

### 3. Update Configuration

Edit `.env` file with your actual values:
- Database credentials
- JWT secrets
- API URLs
- Security settings

## Loading Environment Variables

### Python (Backend Services)

```python
# At the start of main.py
from scripts.load_env import load_env
load_env()  # Loads from .env file

# Or use python-dotenv
from dotenv import load_dotenv
load_dotenv()
```

### Shell Scripts

```bash
# Source the .env file
set -a
source .env
set +a

# Or export variables
export $(cat .env | xargs)
```

### Docker

```yaml
# docker-compose.yml
services:
  bank-backend:
    env_file:
      - .env
    environment:
      - BANK_DB_URL=${BANK_DB_URL}
```

## Environment Variables by Service

### Bank Backend

| Variable | Description | Default |
|----------|-------------|---------|
| `BANK_DB_URL` | PostgreSQL connection string | `postgresql://postgres:postgres@localhost:5432/bank_db` |
| `JWT_SECRET` | Secret for JWT token signing | (required) |
| `ONNX_MODEL_PATH` | Path to ONNX face recognition model | `models/face_recognition.onnx` |
| `ENCLAVE_ENABLED` | Enable Nitro Enclaves | `false` |
| `HSM_ENABLED` | Enable HSM integration | `false` |

### Wallet Backend

| Variable | Description | Default |
|----------|-------------|---------|
| `WALLET_DB_URL` | PostgreSQL connection string | `postgresql://postgres:postgres@localhost:5433/wallet_db` |
| `WALLET_JWT_SECRET` | Secret for JWT token signing | (required) |
| `BANK_BACKEND_URL` | Bank Backend API URL | `http://localhost:8000` |

### POS Backend

| Variable | Description | Default |
|----------|-------------|---------|
| `POS_DB_URL` | PostgreSQL connection string | `postgresql://postgres:postgres@localhost:5434/pos_db` |
| `POS_JWT_SECRET` | Secret for JWT token signing | (required) |
| `BANK_BACKEND_URL` | Bank Backend API URL | `http://localhost:8000` |

## Production Configuration

### Using Secrets Management

**AWS Secrets Manager:**
```python
import boto3
import json

secrets_client = boto3.client('secretsmanager')
secret = secrets_client.get_secret_value(SecretId='biometric-payment-secrets')
secrets = json.loads(secret['SecretString'])

os.environ.update(secrets)
```

**Azure Key Vault:**
```python
from azure.keyvault.secrets import SecretClient
from azure.identity import DefaultAzureCredential

credential = DefaultAzureCredential()
client = SecretClient(vault_url="https://your-vault.vault.azure.net/", credential=credential)

secret = client.get_secret("jwt-secret")
os.environ['JWT_SECRET'] = secret.value
```

### Environment-Specific Files

- `.env.development` - Development settings
- `.env.staging` - Staging environment
- `.env.production` - Production (use secrets manager instead)

## Security Best Practices

1. **Never commit `.env` files** - Add to `.gitignore`
2. **Use strong secrets** - Generate with `secrets.token_urlsafe(32)`
3. **Rotate secrets regularly** - Especially JWT secrets
4. **Use secrets management** - AWS Secrets Manager, Azure Key Vault, etc.
5. **Restrict file permissions** - `chmod 600 .env`
6. **Use different secrets per environment** - Never reuse production secrets

## Validation

Check your environment configuration:

```bash
# Validate .env file
python scripts/validate_env.py

# Or manually check
python -c "from scripts.load_env import load_env; load_env(); import os; print('JWT_SECRET:', 'SET' if os.getenv('JWT_SECRET') else 'MISSING')"
```

## Troubleshooting

### Variables not loading

1. Check file path: `ls -la .env`
2. Check file format: No spaces around `=`
3. Check for quotes: Remove quotes if not needed
4. Reload: Restart your application

### Missing variables

1. Check `.env.example` for required variables
2. Ensure all services have their required variables
3. Use default values where appropriate

