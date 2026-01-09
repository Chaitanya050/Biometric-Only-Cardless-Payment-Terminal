# HSM (Hardware Security Module) Configuration

This directory contains configuration for integrating with HSM for key management and cryptographic operations.

## Supported HSMs

- AWS CloudHSM
- Azure Dedicated HSM
- Google Cloud HSM
- On-premise HSM (Thales, SafeNet, etc.)

## Use Cases

1. **Encryption Key Storage**: Store AES-256 keys for biometric data encryption
2. **Key Generation**: Generate encryption keys securely
3. **Digital Signatures**: Sign biometric templates
4. **Certificate Management**: Manage TLS certificates

## AWS CloudHSM Integration

### Setup

1. Create CloudHSM cluster
2. Initialize HSM
3. Create crypto user
4. Install CloudHSM client

### Configuration

```python
from pycryptoki import Cryptoki

# Initialize HSM connection
hsm = Cryptoki(
    library_path="/opt/cloudhsm/lib/libcloudhsm_pkcs11.so",
    slot_id=0,
    pin="your-pin"
)

# Generate encryption key
key_handle = hsm.generate_key(
    key_type="AES",
    key_length=256
)

# Encrypt biometric data
encrypted = hsm.encrypt(key_handle, biometric_data)
```

## Integration Points

### Bank Backend

Update `bank-backend/encryption.py`:

```python
from hsm_client import HSMClient

hsm_client = HSMClient()

def encrypt_embedding(embedding: np.ndarray) -> str:
    """Encrypt using HSM key"""
    key_handle = hsm_client.get_key("biometric-encryption-key")
    encrypted = hsm_client.encrypt(key_handle, embedding.tobytes())
    return base64.b64encode(encrypted).decode('utf-8')
```

## Security Best Practices

1. **Key Rotation**: Rotate encryption keys regularly
2. **Access Control**: Restrict HSM access to authorized services only
3. **Audit Logging**: Log all HSM operations
4. **Backup**: Backup HSM keys securely
5. **Multi-Factor Authentication**: Require MFA for HSM access

## Production Checklist

- [ ] HSM cluster configured
- [ ] Key management policies defined
- [ ] Access controls configured
- [ ] Backup and recovery procedures tested
- [ ] Monitoring and alerting configured
- [ ] Security audit completed

