"""
SQLAlchemy models for Bank Database
"""

from sqlalchemy import Column, String, Float, DateTime, Integer, Text, Boolean
from sqlalchemy.sql import func
from database import Base
import uuid

class BankUser(Base):
    __tablename__ = "bank_users"
    
    user_id = Column(String, primary_key=True)
    account_number = Column(String, nullable=False, index=True)
    status = Column(String, default="ACTIVE")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())

class BankAccount(Base):
    __tablename__ = "bank_accounts"
    
    account_number = Column(String, primary_key=True)
    ifsc_code = Column(String, nullable=False)
    holder_name = Column(String, nullable=False)
    bank_name = Column(String, nullable=False)
    balance = Column(Float, default=0.0, nullable=False)
    status = Column(String, default="ACTIVE")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())

class BankBiometricTemplate(Base):
    __tablename__ = "bank_biometric_templates"
    
    template_id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, nullable=False, index=True)
    account_number = Column(String, nullable=False, index=True)
    embedding_data = Column(Text, nullable=False)  # Encrypted embedding
    metadata = Column(Text)  # JSON string
    status = Column(String, default="ACTIVE")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())

class BankTransaction(Base):
    __tablename__ = "bank_transactions"
    
    transaction_id = Column(String, primary_key=True)
    account_number = Column(String, nullable=False, index=True)
    merchant_id = Column(String, nullable=False, index=True)
    amount = Column(Float, nullable=False)
    payment_mode = Column(String, nullable=False)  # face_scan, upi, card, etc.
    status = Column(String, nullable=False)  # SUCCESS, FAILED, PENDING
    timestamp = Column(DateTime, nullable=False, index=True)
    created_at = Column(DateTime, server_default=func.now())

class BankMerchant(Base):
    __tablename__ = "bank_merchants"
    
    merchant_id = Column(String, primary_key=True)
    merchant_name = Column(String, nullable=False)
    settlement_account = Column(String, nullable=False)
    settlement_balance = Column(Float, default=0.0)
    status = Column(String, default="ACTIVE")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())

