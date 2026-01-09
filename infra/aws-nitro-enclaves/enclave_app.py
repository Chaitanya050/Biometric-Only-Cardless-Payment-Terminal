"""
Nitro Enclave Application
Handles biometric matching in isolated environment
"""

import socket
import json
import numpy as np
from biometric_service import BiometricService
import boto3
from cryptography.fernet import Fernet

class EnclaveBiometricService:
    """Biometric service running inside Nitro Enclave"""
    
    def __init__(self):
        self.biometric_service = BiometricService()
        self.kms_client = boto3.client('kms', region_name='us-east-1')
        self._load_encryption_key()
    
    def _load_encryption_key(self):
        """Load encryption key from KMS"""
        # In production, use KMS decrypt with enclave attestation
        # For now, use a placeholder
        pass
    
    def match_face(self, embedding: np.ndarray) -> dict:
        """Match face embedding"""
        result = self.biometric_service.search(embedding, threshold=0.7)
        
        if result:
            template_id, confidence = result
            return {
                "matched": True,
                "template_id": template_id,
                "confidence": float(confidence)
            }
        return {"matched": False}
    
    def enroll_face(self, template_id: str, embedding: np.ndarray):
        """Enroll new face template"""
        self.biometric_service.add_template(template_id, embedding)
        return {"success": True}

def handle_request(service: EnclaveBiometricService, request: dict) -> dict:
    """Handle incoming request"""
    action = request.get("action")
    
    if action == "match":
        embedding = np.array(request["embedding"], dtype=np.float32)
        return service.match_face(embedding)
    
    elif action == "enroll":
        template_id = request["template_id"]
        embedding = np.array(request["embedding"], dtype=np.float32)
        return service.enroll_face(template_id, embedding)
    
    else:
        return {"error": "Unknown action"}

def main():
    """Main enclave application"""
    service = EnclaveBiometricService()
    
    # Create VSOCK server
    server = socket.socket(socket.AF_VSOCK, socket.SOCK_STREAM)
    server.bind((socket.VMADDR_CID_ANY, 5000))
    server.listen(32)
    
    print("Enclave biometric service listening on VSOCK port 5000")
    
    while True:
        client, addr = server.accept()
        try:
            # Receive request
            data = client.recv(4096)
            request = json.loads(data.decode())
            
            # Process request
            response = handle_request(service, request)
            
            # Send response
            client.send(json.dumps(response).encode())
        except Exception as e:
            error_response = {"error": str(e)}
            client.send(json.dumps(error_response).encode())
        finally:
            client.close()

if __name__ == "__main__":
    main()

