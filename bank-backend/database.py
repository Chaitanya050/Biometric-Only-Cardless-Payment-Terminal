"""
Database configuration for Bank DB
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

# Database URL - defaults to PostgreSQL
DATABASE_URL = os.getenv("BANK_DB_URL", "postgresql://postgres:postgres@localhost:5432/bank_db")

engine = create_engine(DATABASE_URL, echo=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def init_db():
    """Initialize database tables and hardcoded data"""
    from models import BankUser, BankAccount, BankBiometricTemplate, BankTransaction, BankMerchant
    
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    # Add hardcoded data
    db = SessionLocal()
    try:
        # Check if hardcoded account already exists
        existing = db.query(BankAccount).filter(
            BankAccount.account_number == "50100012345678"
        ).first()
        
        if not existing:
            # Create hardcoded bank account for "Anuj Khatik"
            hardcoded_account = BankAccount(
                account_number="50100012345678",
                ifsc_code="HDFC0001234",
                holder_name="Anuj Khatik",
                bank_name="HDFC Bank",
                balance=50000.00,
                status="ACTIVE"
            )
            db.add(hardcoded_account)
            
            # Create a default merchant for testing
            default_merchant = BankMerchant(
                merchant_id="MERCHANT001",
                merchant_name="Test Store",
                settlement_account="SETTLE001",
                settlement_balance=0.0,
                status="ACTIVE"
            )
            db.add(default_merchant)
            
            db.commit()
            print("✅ Hardcoded bank data initialized: Anuj Khatik account created")
    except Exception as e:
        print(f"⚠️ Error initializing hardcoded data: {e}")
        db.rollback()
    finally:
        db.close()

