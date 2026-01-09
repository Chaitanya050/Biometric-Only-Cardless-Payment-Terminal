"""
Encryption utilities for biometric data
"""

from cryptography.fernet import Fernet
import base64
import numpy as np
import os
import pickle

# Generate or load encryption key
def get_encryption_key():
    """Get or generate encryption key"""
    key_file = "bank_backend_key.key"
    if os.path.exists(key_file):
        with open(key_file, "rb") as f:
            return f.read()
    else:
        key = Fernet.generate_key()
        with open(key_file, "wb") as f:
            f.write(key)
        return key

ENCRYPTION_KEY = get_encryption_key()
cipher = Fernet(ENCRYPTION_KEY)

def encrypt_embedding(embedding: np.ndarray) -> str:
    """Encrypt face embedding array"""
    # Serialize numpy array
    data = pickle.dumps(embedding)
    # Encrypt
    encrypted = cipher.encrypt(data)
    # Encode to base64 string
    return base64.b64encode(encrypted).decode('utf-8')

def decrypt_embedding(encrypted_data: str) -> np.ndarray:
    """Decrypt face embedding array"""
    # Decode from base64
    encrypted_bytes = base64.b64decode(encrypted_data.encode('utf-8'))
    # Decrypt
    decrypted = cipher.decrypt(encrypted_bytes)
    # Deserialize numpy array
    return pickle.loads(decrypted)

