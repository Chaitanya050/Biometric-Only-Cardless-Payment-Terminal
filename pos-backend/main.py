"""
POS Backend - Merchant Operations, Payment Modes, Transaction Cache
Database: POS DB
"""

from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import httpx
import os

from database import SessionLocal, engine, init_db
from models import POSMerchant, POSDevice, POSPaymentMode, POSTransactionCache, POSSettings
from auth import create_access_token, verify_token, get_password_hash, verify_password

app = FastAPI(title="POS Backend API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Bank Backend URL
BANK_BACKEND_URL = os.getenv("BANK_BACKEND_URL", "http://localhost:8000")

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ==================== Pydantic Models ====================

class DeviceRegisterRequest(BaseModel):
    device_id: str
    merchant_id: str
    device_name: str
    device_type: str  # "ANDROID", "TABLET", etc.

class DeviceRegisterResponse(BaseModel):
    success: bool
    device_id: str
    message: str

class PaymentMode(BaseModel):
    mode_id: str
    mode_name: str
    mode_code: str  # "face_scan", "upi", "card", etc.
    enabled: bool
    icon_url: Optional[str] = None

class TransactionCacheRequest(BaseModel):
    transaction_id: str
    merchant_id: str
    amount: float
    payment_mode: str
    status: str
    account_number: Optional[str] = None

class TransactionCacheResponse(BaseModel):
    success: bool
    cache_id: str
    message: str

class CachedTransaction(BaseModel):
    cache_id: str
    transaction_id: str
    merchant_id: str
    amount: float
    payment_mode: str
    status: str
    timestamp: datetime

# ==================== API Endpoints ====================

@app.on_event("startup")
async def startup_event():
    """Initialize database with default payment modes"""
    init_db()
    # Create default payment modes
    db = SessionLocal()
    try:
        existing_modes = db.query(POSPaymentMode).count()
        if existing_modes == 0:
            default_modes = [
                POSPaymentMode(mode_code="face_scan", mode_name="Face Scan", enabled=True),
                POSPaymentMode(mode_code="palm_vein", mode_name="Palm Vein", enabled=True),
                POSPaymentMode(mode_code="upi", mode_name="UPI", enabled=True),
                POSPaymentMode(mode_code="card", mode_name="Card", enabled=True),
                POSPaymentMode(mode_code="netbanking", mode_name="Net Banking", enabled=True),
            ]
            for mode in default_modes:
                db.add(mode)
            db.commit()
            print("✅ Default payment modes created")
    finally:
        db.close()

@app.get("/")
async def root():
    return {
        "service": "POS Backend",
        "version": "1.0.0",
        "status": "operational"
    }

@app.post("/pos/device/register", response_model=DeviceRegisterResponse)
async def register_device(request: DeviceRegisterRequest, db: Session = Depends(get_db)):
    """Register POS device"""
    # Check if merchant exists
    merchant = db.query(POSMerchant).filter(
        POSMerchant.merchant_id == request.merchant_id
    ).first()
    
    if not merchant:
        # Create default merchant for prototype
        merchant = POSMerchant(
            merchant_id=request.merchant_id,
            merchant_name="Test Merchant",
            status="ACTIVE"
        )
        db.add(merchant)
        db.commit()
    
    # Check if device exists
    device = db.query(POSDevice).filter(
        POSDevice.device_id == request.device_id
    ).first()
    
    if device:
        return DeviceRegisterResponse(
            success=True,
            device_id=device.device_id,
            message="Device already registered"
        )
    
    # Create device
    device = POSDevice(
        device_id=request.device_id,
        merchant_id=request.merchant_id,
        device_name=request.device_name,
        device_type=request.device_type,
        status="ACTIVE"
    )
    db.add(device)
    db.commit()
    db.refresh(device)
    
    return DeviceRegisterResponse(
        success=True,
        device_id=device.device_id,
        message="Device registered successfully"
    )

@app.get("/pos/payment-modes", response_model=List[PaymentMode])
async def get_payment_modes(db: Session = Depends(get_db)):
    """Get all available payment modes"""
    modes = db.query(POSPaymentMode).filter(
        POSPaymentMode.enabled == True
    ).all()
    
    return [
        PaymentMode(
            mode_id=mode.mode_id,
            mode_name=mode.mode_name,
            mode_code=mode.mode_code,
            enabled=mode.enabled
        )
        for mode in modes
    ]

@app.post("/pos/transaction/cache", response_model=TransactionCacheResponse)
async def cache_transaction(request: TransactionCacheRequest, db: Session = Depends(get_db)):
    """Cache transaction in POS DB"""
    cache = POSTransactionCache(
        transaction_id=request.transaction_id,
        merchant_id=request.merchant_id,
        amount=request.amount,
        payment_mode=request.payment_mode,
        status=request.status,
        account_number=request.account_number
    )
    db.add(cache)
    db.commit()
    db.refresh(cache)
    
    return TransactionCacheResponse(
        success=True,
        cache_id=cache.cache_id,
        message="Transaction cached successfully"
    )

@app.get("/pos/transactions/cached", response_model=List[CachedTransaction])
async def get_cached_transactions(
    merchant_id: str,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """Get cached transactions for merchant"""
    transactions = db.query(POSTransactionCache).filter(
        POSTransactionCache.merchant_id == merchant_id
    ).order_by(POSTransactionCache.timestamp.desc()).limit(limit).all()
    
    return [
        CachedTransaction(
            cache_id=tx.cache_id,
            transaction_id=tx.transaction_id,
            merchant_id=tx.merchant_id,
            amount=tx.amount,
            payment_mode=tx.payment_mode,
            status=tx.status,
            timestamp=tx.timestamp
        )
        for tx in transactions
    ]

@app.post("/pos/payment/process-face-scan")
async def process_face_scan_payment(
    account_number: str,
    merchant_id: str,
    amount: float,
    face_embedding: List[float],
    db: Session = Depends(get_db)
):
    """
    Process face scan payment.
    This endpoint coordinates between POS DB, Bank Backend for matching and payment.
    """
    # Step 1: Match face with Bank Backend
    async with httpx.AsyncClient() as client:
        try:
            # Match biometric
            match_response = await client.post(
                f"{BANK_BACKEND_URL}/biometric/match",
                json={"face_embedding": face_embedding}
            )
            match_data = match_response.json()
            
            if not match_data.get("matched"):
                raise HTTPException(status_code=401, detail="Face not recognized")
            
            matched_account = match_data.get("account_number")
            if matched_account != account_number:
                raise HTTPException(status_code=403, detail="Account mismatch")
            
            # Step 2: Process payment
            payment_response = await client.post(
                f"{BANK_BACKEND_URL}/payment/initiate",
                json={
                    "account_number": account_number,
                    "merchant_id": merchant_id,
                    "amount": amount,
                    "payment_mode": "face_scan"
                }
            )
            payment_data = payment_response.json()
            
            if not payment_data.get("success"):
                raise HTTPException(status_code=400, detail="Payment failed")
            
            # Step 3: Cache in POS DB
            cache = POSTransactionCache(
                transaction_id=payment_data["transaction_id"],
                merchant_id=merchant_id,
                amount=amount,
                payment_mode="face_scan",
                status="SUCCESS",
                account_number=account_number
            )
            db.add(cache)
            db.commit()
            
            return {
                "success": True,
                "transaction_id": payment_data["transaction_id"],
                "message": "Payment processed successfully"
            }
        except httpx.RequestError:
            raise HTTPException(status_code=503, detail="Bank Backend unavailable")

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "pos-backend"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)

