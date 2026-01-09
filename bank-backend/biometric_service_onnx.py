"""
Enhanced Biometric Service with ONNX Model Support
Replaces prototype embedding with real face recognition
"""

from biometric_service import BiometricService
from models.onnx_face_embedding import ONNXFaceEmbeddingExtractor
import numpy as np
import os

class EnhancedBiometricService(BiometricService):
    """
    Enhanced biometric service that uses real ONNX model for face embedding.
    Falls back to prototype if model not available.
    """
    
    def __init__(self, embedding_dim: int = 512, onnx_model_path: Optional[str] = None):
        super().__init__(embedding_dim)
        self.face_extractor = None
        
        if onnx_model_path and os.path.exists(onnx_model_path):
            try:
                self.face_extractor = ONNXFaceEmbeddingExtractor(
                    model_path=onnx_model_path,
                    embedding_dim=embedding_dim
                )
                print("✅ ONNX face extractor initialized")
            except Exception as e:
                print(f"⚠️ Failed to load ONNX model: {e}")
                print("   Falling back to prototype embedding")
        else:
            print("⚠️ ONNX model path not provided or not found")
            print("   Using prototype embedding (NOT SECURE FOR PRODUCTION)")
    
    def extract_embedding_from_image(self, image_path: str, face_box: tuple) -> Optional[np.ndarray]:
        """
        Extract embedding from image file.
        
        Args:
            image_path: Path to image file
            face_box: (x, y, width, height) bounding box
        
        Returns:
            Face embedding or None
        """
        import cv2
        
        frame = cv2.imread(image_path)
        if frame is None:
            return None
        
        if self.face_extractor:
            return self.face_extractor.extract_embedding(frame, face_box)
        else:
            # Fallback to prototype (NOT SECURE)
            return self._prototype_embedding(frame, face_box)
    
    def _prototype_embedding(self, frame: np.ndarray, face_box: tuple) -> np.ndarray:
        """Prototype embedding (NOT SECURE - for testing only)"""
        x, y, w, h = face_box
        face_region = frame[y:y+h, x:x+w]
        face_gray = cv2.cvtColor(face_region, cv2.COLOR_BGR2GRAY)
        face_resized = cv2.resize(face_gray, (64, 64))
        
        np.random.seed(int(np.sum(face_resized) % 1000000))
        embedding = np.random.randn(self.embedding_dim).astype(np.float32)
        embedding = embedding / np.linalg.norm(embedding)
        
        return embedding

