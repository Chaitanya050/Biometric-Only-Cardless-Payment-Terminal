"""
Database configuration for Wallet DB
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

# Database URL
DATABASE_URL = os.getenv("WALLET_DB_URL", "postgresql://postgres:postgres@localhost:5432/wallet_db")

engine = create_engine(DATABASE_URL, echo=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def init_db():
    """Initialize database tables"""
    from models import WalletUser, WalletKYC, WalletLinkedBank, WalletTxView, WalletDevice, WalletNotification
    
    # Create all tables
    Base.metadata.create_all(bind=engine)

