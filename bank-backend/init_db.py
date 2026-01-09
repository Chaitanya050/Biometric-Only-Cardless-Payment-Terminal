"""
Initialize Bank Database with hardcoded data
Run this script to set up the database
"""

from database import init_db

if __name__ == "__main__":
    print("Initializing Bank Database...")
    init_db()
    print("✅ Bank Database initialized successfully!")
    print("✅ Hardcoded account 'Anuj Khatik' is ready for testing")

