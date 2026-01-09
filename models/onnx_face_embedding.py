"""
Real ONNX Face Embedding Extraction
Replaces prototype embedding with actual face recognition model
"""

import cv2
import numpy as np
import onnxruntime as ort
from typing import Optional, List
import os

class ONNXFaceEmbeddingExtractor:
    """
    Extracts 512-dimensional face embeddings using ONNX face recognition model.
    Supports models like ArcFace, FaceNet, or other ONNX-compatible models.
    """
    
    def __init__(self, model_path: str, embedding_dim: int = 512):
        """
        Initialize ONNX face embedding extractor.
        
        Args:
            model_path: Path to ONNX model file
            embedding_dim: Expected embedding dimension (default: 512)
        """
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"ONNX model not found at: {model_path}")
        
        self.embedding_dim = embedding_dim
        self.input_size = (112, 112)  # Standard face recognition input size
        
        # Initialize ONNX Runtime session
        self.session = ort.InferenceSession(
            model_path,
            providers=['CPUExecutionProvider', 'CUDAExecutionProvider']  # Try GPU first, fallback to CPU
        )
        
        # Get input/output details
        self.input_name = self.session.get_inputs()[0].name
        self.output_name = self.session.get_outputs()[0].name
        
        print(f"✅ ONNX model loaded: {model_path}")
        print(f"   Input: {self.input_name}, Output: {self.output_name}")
        print(f"   Embedding dimension: {embedding_dim}")
    
    def preprocess_face(self, frame: np.ndarray, face_box: tuple) -> np.ndarray:
        """
        Preprocess face region for embedding extraction.
        
        Args:
            frame: Input image frame
            face_box: (x, y, width, height) bounding box
        
        Returns:
            Preprocessed face array ready for model input
        """
        x, y, w, h = face_box
        
        # Extract face region with padding
        padding = 0.1
        pad_x = int(w * padding)
        pad_y = int(h * padding)
        
        x_start = max(0, x - pad_x)
        y_start = max(0, y - pad_y)
        x_end = min(frame.shape[1], x + w + pad_x)
        y_end = min(frame.shape[0], y + h + pad_y)
        
        face = frame[y_start:y_end, x_start:x_end]
        
        # Resize to model input size
        face_resized = cv2.resize(face, self.input_size)
        
        # Convert BGR to RGB
        face_rgb = cv2.cvtColor(face_resized, cv2.COLOR_BGR2RGB)
        
        # Normalize to [0, 1]
        face_normalized = face_rgb.astype(np.float32) / 255.0
        
        # Normalize to [-1, 1] (common for face recognition models)
        face_normalized = (face_normalized - 0.5) / 0.5
        
        # Add batch dimension and transpose to CHW format
        face_batch = np.expand_dims(face_normalized, axis=0)
        face_batch = np.transpose(face_batch, (0, 3, 1, 2))
        
        return face_batch
    
    def extract_embedding(self, frame: np.ndarray, face_box: tuple) -> Optional[np.ndarray]:
        """
        Extract face embedding from frame.
        
        Args:
            frame: Input image frame (BGR format)
            face_box: (x, y, width, height) bounding box
        
        Returns:
            512-dimensional numpy array or None if extraction fails
        """
        try:
            # Preprocess face
            face_input = self.preprocess_face(frame, face_box)
            
            # Run inference
            outputs = self.session.run([self.output_name], {self.input_name: face_input})
            embedding = outputs[0][0]  # Remove batch dimension
            
            # Normalize embedding (L2 normalization)
            norm = np.linalg.norm(embedding)
            if norm > 0:
                embedding = embedding / norm
            
            # Ensure correct dimension
            if len(embedding) != self.embedding_dim:
                print(f"⚠️ Warning: Embedding dimension mismatch. Expected {self.embedding_dim}, got {len(embedding)}")
                # Truncate or pad if needed
                if len(embedding) > self.embedding_dim:
                    embedding = embedding[:self.embedding_dim]
                else:
                    padding = np.zeros(self.embedding_dim - len(embedding))
                    embedding = np.concatenate([embedding, padding])
            
            return embedding.astype(np.float32)
            
        except Exception as e:
            print(f"❌ Error extracting embedding: {e}")
            return None
    
    def extract_embedding_from_detection(
        self,
        frame: np.ndarray,
        detection_result: dict
    ) -> Optional[np.ndarray]:
        """
        Extract embedding from face detection result.
        
        Args:
            frame: Input image frame
            detection_result: Dictionary with 'bbox' key containing (x, y, w, h)
        
        Returns:
            Face embedding or None
        """
        if 'bbox' in detection_result:
            x, y, w, h = detection_result['bbox']
            return self.extract_embedding(frame, (x, y, w, h))
        elif 'landmarks' in detection_result:
            # Extract bounding box from landmarks
            landmarks = detection_result['landmarks']
            xs = [lm.x if hasattr(lm, 'x') else lm[0] for lm in landmarks]
            ys = [lm.y if hasattr(lm, 'y') else lm[1] for lm in landmarks]
            
            x = int(min(xs) * frame.shape[1])
            y = int(min(ys) * frame.shape[0])
            w = int((max(xs) - min(xs)) * frame.shape[1])
            h = int((max(ys) - min(ys)) * frame.shape[0])
            
            return self.extract_embedding(frame, (x, y, w, h))
        
        return None

# Example usage and model download instructions
"""
To use this extractor:

1. Download a face recognition ONNX model:
   - ArcFace: https://github.com/onnx/models/tree/main/vision/body_analysis/arcface
   - FaceNet: Convert from TensorFlow
   - Or use models from: https://github.com/deepinsight/insightface

2. Place model file in models/ directory:
   models/
   └── face_recognition.onnx

3. Initialize:
   extractor = ONNXFaceEmbeddingExtractor(
       model_path="models/face_recognition.onnx",
       embedding_dim=512
   )

4. Extract embedding:
   embedding = extractor.extract_embedding(frame, (x, y, w, h))
"""

