"""
Initialize Wallet Database
"""

from database import init_db

if __name__ == "__main__":
    print("Initializing Wallet Database...")
    init_db()
    print("✅ Wallet Database initialized successfully!")

