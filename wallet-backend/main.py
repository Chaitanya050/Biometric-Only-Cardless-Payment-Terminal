"""
Wallet Backend - User Enrollment, KYC, Linked Banks, Transaction Views
Database: Wallet DB
"""

from fastapi import FastAPI, HTTPException, Depends, status, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr
from typing import List, Optional
from datetime import datetime
import httpx
import os

from database import SessionLocal, engine, init_db
from models import WalletUser, WalletKYC, WalletLinkedBank, WalletTxView, WalletDevice, WalletNotification
from auth import create_access_token, get_password_hash, verify_password
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

app = FastAPI(title="Wallet Backend API", version="1.0.0")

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

# Security
security = HTTPBearer()

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Dependency to verify token
def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    from auth import verify_token
    try:
        user_id = verify_token(credentials.credentials)
        return user_id
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid authentication credentials")

# ==================== Pydantic Models ====================

class RegisterRequest(BaseModel):
    phone_number: str
    email: EmailStr
    full_name: str
    password: str

class RegisterResponse(BaseModel):
    success: bool
    user_id: str
    message: str

class LoginRequest(BaseModel):
    phone_number: str
    password: str

class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str
    full_name: str

class KYCSubmitRequest(BaseModel):
    id_type: str  # "AADHAAR", "PAN", "PASSPORT"
    id_number: str
    # Files will be uploaded separately

class KYCSubmitResponse(BaseModel):
    success: bool
    kyc_id: str
    status: str
    message: str

class LinkBankRequest(BaseModel):
    account_number: str
    ifsc_code: str
    holder_name: str

class LinkBankResponse(BaseModel):
    success: bool
    linked_bank_id: str
    holder_name: str
    bank_name: str
    message: str

class LinkedBankResponse(BaseModel):
    linked_bank_id: str
    account_number: str
    ifsc_code: str
    holder_name: str
    bank_name: str
    status: str

class TransactionView(BaseModel):
    transaction_id: str
    amount: float
    type: str  # "DEBIT", "CREDIT"
    merchant_name: Optional[str]
    payment_mode: str
    status: str
    timestamp: datetime

# ==================== API Endpoints ====================

@app.on_event("startup")
async def startup_event():
    """Initialize database"""
    init_db()

@app.get("/")
async def root():
    return {
        "service": "Wallet Backend",
        "version": "1.0.0",
        "status": "operational"
    }

@app.post("/auth/register", response_model=RegisterResponse)
async def register(request: RegisterRequest, db: Session = Depends(get_db)):
    """Register new wallet user"""
    # Check if user exists
    existing = db.query(WalletUser).filter(
        WalletUser.phone_number == request.phone_number
    ).first()
    
    if existing:
        raise HTTPException(status_code=400, detail="User already exists")
    
    # Create user
    user = WalletUser(
        phone_number=request.phone_number,
        email=request.email,
        full_name=request.full_name,
        password_hash=get_password_hash(request.password),
        status="ACTIVE"
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    
    return RegisterResponse(
        success=True,
        user_id=user.user_id,
        message="User registered successfully"
    )

@app.post("/auth/login", response_model=LoginResponse)
async def login(request: LoginRequest, db: Session = Depends(get_db)):
    """Login user"""
    user = db.query(WalletUser).filter(
        WalletUser.phone_number == request.phone_number
    ).first()
    
    if not user or not verify_password(request.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    if user.status != "ACTIVE":
        raise HTTPException(status_code=403, detail="User account is inactive")
    
    access_token = create_access_token(data={"sub": user.user_id})
    
    return LoginResponse(
        access_token=access_token,
        user_id=user.user_id,
        full_name=user.full_name
    )

@app.post("/kyc/submit", response_model=KYCSubmitResponse)
async def submit_kyc(
    request: KYCSubmitRequest,
    id_document: UploadFile = File(...),
    selfie: UploadFile = File(...),
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Submit KYC documents"""
    user = db.query(WalletUser).filter(WalletUser.user_id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Save uploaded files (prototype - in production, use cloud storage)
    upload_dir = "uploads/kyc"
    os.makedirs(upload_dir, exist_ok=True)
    
    id_path = f"{upload_dir}/{user_id}_id_{datetime.now().timestamp()}.jpg"
    selfie_path = f"{upload_dir}/{user_id}_selfie_{datetime.now().timestamp()}.jpg"
    
    with open(id_path, "wb") as f:
        f.write(await id_document.read())
    
    with open(selfie_path, "wb") as f:
        f.write(await selfie.read())
    
    # Create KYC record
    kyc = WalletKYC(
        user_id=user_id,
        id_type=request.id_type,
        id_number=request.id_number,
        id_document_path=id_path,
        selfie_path=selfie_path,
        status="PENDING"  # In production, verify with external service
    )
    db.add(kyc)
    db.commit()
    db.refresh(kyc)
    
    return KYCSubmitResponse(
        success=True,
        kyc_id=kyc.kyc_id,
        status=kyc.status,
        message="KYC submitted successfully"
    )

@app.post("/wallet/link-bank", response_model=LinkBankResponse)
async def link_bank(
    request: LinkBankRequest,
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Link bank account - validates with Bank Backend"""
    # Validate with Bank Backend
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                f"{BANK_BACKEND_URL}/bank/validate",
                json={
                    "account_number": request.account_number,
                    "ifsc_code": request.ifsc_code,
                    "holder_name": request.holder_name
                }
            )
            bank_data = response.json()
            
            if not bank_data.get("valid"):
                raise HTTPException(status_code=400, detail="Bank account validation failed")
            
            # Check if already linked
            existing = db.query(WalletLinkedBank).filter(
                WalletLinkedBank.user_id == user_id,
                WalletLinkedBank.account_number == request.account_number
            ).first()
            
            if existing:
                raise HTTPException(status_code=400, detail="Bank account already linked")
            
            # Create linked bank record
            linked_bank = WalletLinkedBank(
                user_id=user_id,
                account_number=request.account_number,
                ifsc_code=request.ifsc_code,
                holder_name=bank_data["holder_name"],
                bank_name=bank_data["bank_name"],
                status="ACTIVE"
            )
            db.add(linked_bank)
            db.commit()
            db.refresh(linked_bank)
            
            return LinkBankResponse(
                success=True,
                linked_bank_id=linked_bank.linked_bank_id,
                holder_name=linked_bank.holder_name,
                bank_name=linked_bank.bank_name,
                message="Bank account linked successfully"
            )
        except httpx.RequestError:
            raise HTTPException(status_code=503, detail="Bank Backend unavailable")

@app.get("/wallet/linked-banks", response_model=List[LinkedBankResponse])
async def get_linked_banks(
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all linked bank accounts"""
    linked_banks = db.query(WalletLinkedBank).filter(
        WalletLinkedBank.user_id == user_id,
        WalletLinkedBank.status == "ACTIVE"
    ).all()
    
    return [
        LinkedBankResponse(
            linked_bank_id=lb.linked_bank_id,
            account_number=lb.account_number,
            ifsc_code=lb.ifsc_code,
            holder_name=lb.holder_name,
            bank_name=lb.bank_name,
            status=lb.status
        )
        for lb in linked_banks
    ]

@app.get("/wallet/transactions/view", response_model=List[TransactionView])
async def get_transactions(
    user_id: str = Depends(get_current_user),
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """Get transaction view from Wallet DB"""
    transactions = db.query(WalletTxView).filter(
        WalletTxView.user_id == user_id
    ).order_by(WalletTxView.timestamp.desc()).limit(limit).all()
    
    return [
        TransactionView(
            transaction_id=tx.transaction_id,
            amount=tx.amount,
            type=tx.type,
            merchant_name=tx.merchant_name,
            payment_mode=tx.payment_mode,
            status=tx.status,
            timestamp=tx.timestamp
        )
        for tx in transactions
    ]

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "wallet-backend"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)

