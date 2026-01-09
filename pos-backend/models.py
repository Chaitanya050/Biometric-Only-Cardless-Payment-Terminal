"""
SQLAlchemy models for POS Database
"""

from sqlalchemy import Column, String, Float, DateTime, Text, Boolean
from sqlalchemy.sql import func
from database import Base
import uuid

class POSMerchant(Base):
    __tablename__ = "pos_merchants"
    
    merchant_id = Column(String, primary_key=True)
    merchant_name = Column(String, nullable=False)
    status = Column(String, default="ACTIVE")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())

class POSDevice(Base):
    __tablename__ = "pos_devices"
    
    device_id = Column(String, primary_key=True)
    merchant_id = Column(String, nullable=False, index=True)
    device_name = Column(String, nullable=False)
    device_type = Column(String)
    status = Column(String, default="ACTIVE")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())

class POSPaymentMode(Base):
    __tablename__ = "pos_payment_modes"
    
    mode_id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    mode_code = Column(String, unique=True, nullable=False)  # face_scan, upi, card, etc.
    mode_name = Column(String, nullable=False)
    enabled = Column(Boolean, default=True)
    icon_url = Column(String)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())

class POSTransactionCache(Base):
    __tablename__ = "pos_transactions_cache"
    
    cache_id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    transaction_id = Column(String, nullable=False, index=True)
    merchant_id = Column(String, nullable=False, index=True)
    amount = Column(Float, nullable=False)
    payment_mode = Column(String, nullable=False)
    status = Column(String, nullable=False)
    account_number = Column(String)
    timestamp = Column(DateTime, server_default=func.now(), index=True)
    created_at = Column(DateTime, server_default=func.now())

class POSSettings(Base):
    __tablename__ = "pos_settings"
    
    setting_id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    merchant_id = Column(String, nullable=False, index=True)
    setting_key = Column(String, nullable=False)
    setting_value = Column(Text)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())

