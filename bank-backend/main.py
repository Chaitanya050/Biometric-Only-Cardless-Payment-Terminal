"""
Bank Backend - Master Banking & Biometric Server
Handles: Biometric matching, Debit/Credit, Bank account validation
Database: Bank DB (Master Truth)
"""

from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
import numpy as np
import base64
import json
from datetime import datetime

from database import SessionLocal, engine, init_db
from models import BankUser, BankAccount, BankBiometricTemplate, BankTransaction, BankMerchant
from biometric_service import BiometricService
from encryption import encrypt_embedding, decrypt_embedding

app = FastAPI(title="Bank Backend API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize biometric service
biometric_service = BiometricService()

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ==================== Pydantic Models ====================

class BankValidateRequest(BaseModel):
    account_number: str
    ifsc_code: str
    holder_name: str

class BankValidateResponse(BaseModel):
    valid: bool
    holder_name: Optional[str] = None
    bank_name: Optional[str] = None
    account_number: Optional[str] = None
    ifsc_code: Optional[str] = None

class BiometricEnrollRequest(BaseModel):
    user_id: str
    account_number: str
    face_embedding: List[float]  # 512-dim vector
    metadata: Optional[dict] = None

class BiometricEnrollResponse(BaseModel):
    success: bool
    template_id: str
    message: str

class BiometricMatchRequest(BaseModel):
    face_embedding: List[float]
    account_number: Optional[str] = None

class BiometricMatchResponse(BaseModel):
    matched: bool
    user_id: Optional[str] = None
    account_number: Optional[str] = None
    confidence: Optional[float] = None
    message: str

class PaymentInitiateRequest(BaseModel):
    account_number: str
    merchant_id: str
    amount: float
    payment_mode: str  # "face_scan", "upi", "card", etc.
    transaction_id: Optional[str] = None

class PaymentInitiateResponse(BaseModel):
    success: bool
    transaction_id: str
    new_balance: float
    message: str

class BalanceRequest(BaseModel):
    account_number: str

class BalanceResponse(BaseModel):
    account_number: str
    balance: float
    currency: str = "INR"

# ==================== API Endpoints ====================

@app.on_event("startup")
async def startup_event():
    """Initialize database with hardcoded data"""
    init_db()

@app.get("/")
async def root():
    return {
        "service": "Bank Backend",
        "version": "1.0.0",
        "status": "operational"
    }

@app.post("/bank/validate", response_model=BankValidateResponse)
async def validate_bank_account(request: BankValidateRequest, db: Session = Depends(get_db)):
    """
    Validate bank account details.
    Checks against hardcoded database including "Anuj Khatik" account.
    """
    account = db.query(BankAccount).filter(
        BankAccount.account_number == request.account_number,
        BankAccount.ifsc_code == request.ifsc_code,
        BankAccount.holder_name.ilike(request.holder_name)
    ).first()
    
    if account and account.status == "ACTIVE":
        return BankValidateResponse(
            valid=True,
            holder_name=account.holder_name,
            bank_name=account.bank_name,
            account_number=account.account_number,
            ifsc_code=account.ifsc_code
        )
    
    return BankValidateResponse(valid=False, message="Account not found or inactive")

@app.post("/biometric/enroll", response_model=BiometricEnrollResponse)
async def enroll_biometric(request: BiometricEnrollRequest, db: Session = Depends(get_db)):
    """
    Enroll user's face biometric template.
    Stores encrypted embedding in Bank DB.
    """
    # Verify account exists
    account = db.query(BankAccount).filter(
        BankAccount.account_number == request.account_number
    ).first()
    
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    
    # Check if user exists
    user = db.query(BankUser).filter(BankUser.user_id == request.user_id).first()
    if not user:
        user = BankUser(
            user_id=request.user_id,
            account_number=request.account_number,
            status="ACTIVE"
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    
    # Encrypt embedding
    embedding_array = np.array(request.face_embedding, dtype=np.float32)
    encrypted_data = encrypt_embedding(embedding_array)
    
    # Store biometric template
    template = BankBiometricTemplate(
        user_id=request.user_id,
        account_number=request.account_number,
        embedding_data=encrypted_data,
        metadata=json.dumps(request.metadata or {}),
        status="ACTIVE"
    )
    db.add(template)
    db.commit()
    db.refresh(template)
    
    # Update FAISS index
    biometric_service.add_template(template.template_id, embedding_array)
    
    return BiometricEnrollResponse(
        success=True,
        template_id=template.template_id,
        message="Biometric enrolled successfully"
    )

@app.post("/biometric/match", response_model=BiometricMatchResponse)
async def match_biometric(request: BiometricMatchRequest, db: Session = Depends(get_db)):
    """
    Match face embedding against enrolled templates.
    Returns matched user if confidence > threshold.
    """
    embedding_array = np.array(request.face_embedding, dtype=np.float32)
    
    # Search in FAISS index
    match_result = biometric_service.search(embedding_array, threshold=0.7)
    
    if match_result:
        template_id, confidence = match_result
        template = db.query(BankBiometricTemplate).filter(
            BankBiometricTemplate.template_id == template_id
        ).first()
        
        if template and template.status == "ACTIVE":
            return BiometricMatchResponse(
                matched=True,
                user_id=template.user_id,
                account_number=template.account_number,
                confidence=float(confidence),
                message="Face matched successfully"
            )
    
    return BiometricMatchResponse(
        matched=False,
        message="No matching face found"
    )

@app.post("/payment/initiate", response_model=PaymentInitiateResponse)
async def initiate_payment(request: PaymentInitiateRequest, db: Session = Depends(get_db)):
    """
    Process payment: Debit from user account, Credit to merchant.
    This is the MASTER payment processing endpoint.
    """
    # Get user account
    account = db.query(BankAccount).filter(
        BankAccount.account_number == request.account_number
    ).first()
    
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    
    if account.status != "ACTIVE":
        raise HTTPException(status_code=400, detail="Account is not active")
    
    # Check balance
    if account.balance < request.amount:
        raise HTTPException(status_code=400, detail="Insufficient balance")
    
    # Get merchant
    merchant = db.query(BankMerchant).filter(
        BankMerchant.merchant_id == request.merchant_id
    ).first()
    
    if not merchant:
        raise HTTPException(status_code=404, detail="Merchant not found")
    
    # Generate transaction ID
    transaction_id = request.transaction_id or f"TXN{datetime.now().strftime('%Y%m%d%H%M%S%f')}"
    
    # Debit from user account
    account.balance -= request.amount
    
    # Credit to merchant settlement account
    merchant.settlement_balance += request.amount
    
    # Create transaction record
    transaction = BankTransaction(
        transaction_id=transaction_id,
        account_number=request.account_number,
        merchant_id=request.merchant_id,
        amount=request.amount,
        payment_mode=request.payment_mode,
        status="SUCCESS",
        timestamp=datetime.now()
    )
    
    db.add(transaction)
    db.commit()
    db.refresh(account)
    
    return PaymentInitiateResponse(
        success=True,
        transaction_id=transaction_id,
        new_balance=float(account.balance),
        message="Payment processed successfully"
    )

@app.get("/account/balance", response_model=BalanceResponse)
async def get_balance(account_number: str, db: Session = Depends(get_db)):
    """Get account balance"""
    account = db.query(BankAccount).filter(
        BankAccount.account_number == account_number
    ).first()
    
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    
    return BalanceResponse(
        account_number=account.account_number,
        balance=float(account.balance)
    )

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "bank-backend"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

