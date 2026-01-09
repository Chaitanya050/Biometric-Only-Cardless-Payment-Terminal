"""
SQLAlchemy models for Wallet Database
"""

from sqlalchemy import Column, String, Float, DateTime, Text, ForeignKey
from sqlalchemy.sql import func
from database import Base
import uuid

class WalletUser(Base):
    __tablename__ = "wallet_users"
    
    user_id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    phone_number = Column(String, unique=True, nullable=False, index=True)
    email = Column(String, nullable=False)
    full_name = Column(String, nullable=False)
    password_hash = Column(String, nullable=False)
    status = Column(String, default="ACTIVE")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())

class WalletKYC(Base):
    __tablename__ = "wallet_kyc"
    
    kyc_id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("wallet_users.user_id"), nullable=False, index=True)
    id_type = Column(String, nullable=False)  # AADHAAR, PAN, PASSPORT
    id_number = Column(String, nullable=False)
    id_document_path = Column(String)
    selfie_path = Column(String)
    status = Column(String, default="PENDING")  # PENDING, APPROVED, REJECTED
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())

class WalletLinkedBank(Base):
    __tablename__ = "wallet_linked_banks"
    
    linked_bank_id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("wallet_users.user_id"), nullable=False, index=True)
    account_number = Column(String, nullable=False)
    ifsc_code = Column(String, nullable=False)
    holder_name = Column(String, nullable=False)
    bank_name = Column(String, nullable=False)
    status = Column(String, default="ACTIVE")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())

class WalletTxView(Base):
    __tablename__ = "wallet_tx_view"
    
    view_id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("wallet_users.user_id"), nullable=False, index=True)
    transaction_id = Column(String, nullable=False, index=True)
    account_number = Column(String)
    amount = Column(Float, nullable=False)
    type = Column(String, nullable=False)  # DEBIT, CREDIT
    merchant_name = Column(String)
    payment_mode = Column(String)
    status = Column(String)
    timestamp = Column(DateTime, nullable=False, index=True)
    created_at = Column(DateTime, server_default=func.now())

class WalletDevice(Base):
    __tablename__ = "wallet_devices"
    
    device_id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("wallet_users.user_id"), nullable=False, index=True)
    device_token = Column(String)
    device_type = Column(String)  # ANDROID, IOS
    status = Column(String, default="ACTIVE")
    created_at = Column(DateTime, server_default=func.now())

class WalletNotification(Base):
    __tablename__ = "wallet_notifications"
    
    notification_id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("wallet_users.user_id"), nullable=False, index=True)
    title = Column(String, nullable=False)
    message = Column(Text, nullable=False)
    type = Column(String)  # TRANSACTION, KYC, GENERAL
    read = Column(String, default="NO")
    created_at = Column(DateTime, server_default=func.now())

