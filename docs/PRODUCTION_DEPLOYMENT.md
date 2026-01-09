# Production Deployment Guide

## Security Enhancements

### 1. ONNX Face Recognition Model

**Status**: Structure ready, model needs to be added

**Steps**:
1. Download or train a face recognition ONNX model (ArcFace, FaceNet, etc.)
2. Place model in `models/face_recognition.onnx`
3. Update `bank-backend/main.py` to use `EnhancedBiometricService`

**Model Sources**:
- [ONNX Model Zoo](https://github.com/onnx/models)
- [InsightFace](https://github.com/deepinsight/insightface)
- [FaceNet](https://github.com/davidsandberg/facenet)

### 2. AWS Nitro Enclaves

**Purpose**: Isolated execution for biometric processing

**Setup**:
1. Follow instructions in `infra/aws-nitro-enclaves/README.md`
2. Build and deploy enclave image
3. Update Bank Backend to use enclave client

**Benefits**:
- Isolated memory space
- Tamper-proof execution
- Enhanced security for sensitive operations

### 3. HSM Integration

**Purpose**: Secure key management

**Setup**:
1. Provision HSM (AWS CloudHSM, Azure Dedicated HSM, etc.)
2. Configure key management
3. Update encryption service to use HSM

**See**: `infra/hsm/README.md` for detailed instructions

## Deployment Architecture

```
┌─────────────────────────────────────────┐
│         Load Balancer (ALB)             │
└──────────────┬──────────────────────────┘
               │
    ┌──────────┴──────────┐
    │                     │
┌───▼────┐          ┌────▼───┐
│ Bank   │          │ Wallet │
│ Backend│          │ Backend │
└───┬────┘          └────┬───┘
    │                    │
    │ VSOCK              │
    │                    │
┌───▼────────────────────▼───┐
│   Nitro Enclave            │
│   - Biometric Matching     │
│   - FAISS Index            │
└────────────────────────────┘
         │
         │ HSM
         │
┌────────▼────────┐
│   CloudHSM      │
│   - Key Storage │
└─────────────────┘
```

## Environment Variables

### Bank Backend

```bash
# Database
BANK_DB_URL=postgresql://user:pass@host:5432/bank_db

# Security
JWT_SECRET=<strong-random-secret>
ENCRYPTION_KEY_PATH=/secure/path/to/key

# ONNX Model
ONNX_MODEL_PATH=models/face_recognition.onnx

# Nitro Enclave
ENCLAVE_CID=16
ENCLAVE_ENABLED=true

# HSM
HSM_ENABLED=true
HSM_LIBRARY_PATH=/opt/cloudhsm/lib/libcloudhsm_pkcs11.so
HSM_SLOT_ID=0
```

### Wallet Backend

```bash
WALLET_DB_URL=postgresql://user:pass@host:5433/wallet_db
BANK_BACKEND_URL=https://bank-api.example.com
JWT_SECRET=<strong-random-secret>
```

### POS Backend

```bash
POS_DB_URL=postgresql://user:pass@host:5434/pos_db
BANK_BACKEND_URL=https://bank-api.example.com
```

## Security Checklist

### Pre-Production

- [ ] Replace all default passwords
- [ ] Enable HTTPS/TLS everywhere
- [ ] Configure CORS properly
- [ ] Set up rate limiting
- [ ] Enable request logging
- [ ] Configure firewall rules
- [ ] Set up monitoring and alerts
- [ ] Perform security audit
- [ ] Test failover scenarios
- [ ] Document incident response procedures

### Database Security

- [ ] Use encrypted connections (SSL/TLS)
- [ ] Enable database encryption at rest
- [ ] Configure backup encryption
- [ ] Set up database access controls
- [ ] Enable audit logging

### Application Security

- [ ] Enable JWT token expiration
- [ ] Implement token refresh mechanism
- [ ] Add request rate limiting
- [ ] Enable CORS with specific origins
- [ ] Sanitize all inputs
- [ ] Validate all API requests
- [ ] Enable security headers

### Infrastructure Security

- [ ] Use VPC for network isolation
- [ ] Configure security groups properly
- [ ] Enable WAF (Web Application Firewall)
- [ ] Set up DDoS protection
- [ ] Configure auto-scaling
- [ ] Enable health checks
- [ ] Set up disaster recovery

## Monitoring

### Key Metrics

- API response times
- Error rates
- Biometric matching accuracy
- Transaction success rates
- Database connection pool usage
- Enclave health status
- HSM operation latency

### Alerts

- High error rates
- Slow response times
- Database connection failures
- Enclave unavailability
- HSM connection issues
- Unusual transaction patterns

## Compliance

### PCI DSS (if handling card data)

- Encrypt card data at rest and in transit
- Implement access controls
- Regular security testing
- Maintain audit logs

### GDPR (if handling EU data)

- Data encryption
- Right to deletion
- Data portability
- Privacy by design

### Biometric Data Regulations

- Explicit consent for biometric collection
- Secure storage
- Right to deletion
- Regular security audits

## Backup and Recovery

### Database Backups

- Daily automated backups
- Encrypted backup storage
- Test restore procedures monthly
- Maintain backup retention policy

### Application Backups

- Configuration backups
- Model file backups
- Key backups (stored in HSM)

### Disaster Recovery

- RTO (Recovery Time Objective): < 1 hour
- RPO (Recovery Point Objective): < 15 minutes
- Regular DR drills
- Documented recovery procedures

## Performance Optimization

- Database connection pooling
- Redis caching for frequent queries
- CDN for static assets
- Load balancing
- Auto-scaling based on metrics
- Database query optimization
- API response caching

## Cost Optimization

- Use reserved instances for stable workloads
- Auto-scale down during low traffic
- Use spot instances for non-critical workloads
- Optimize database storage
- Monitor and optimize API costs

