"""
Face Embedding Extraction
Uses ONNX model for face recognition
"""

import cv2
import numpy as np
import onnxruntime as ort
from typing import Optional, List
import os

class FaceEmbeddingExtractor:
    """
    Extracts 512-dimensional face embeddings using ONNX model.
    For prototype, uses a simplified approach.
    In production, use trained face recognition model (ArcFace, FaceNet, etc.)
    """
    
    def __init__(self, model_path: Optional[str] = None):
        self.embedding_dim = 512
        self.input_size = (112, 112)  # Standard face recognition input size
        
        # For prototype, we'll use a placeholder approach
        # In production, load actual ONNX model:
        # if model_path and os.path.exists(model_path):
        #     self.session = ort.InferenceSession(model_path)
        # else:
        #     raise FileNotFoundError("Face recognition model not found")
        
        self.model_loaded = False
        if model_path and os.path.exists(model_path):
            try:
                self.session = ort.InferenceSession(model_path)
                self.model_loaded = True
            except:
                print("⚠️ Could not load ONNX model, using prototype mode")
                self.model_loaded = False
    
    def preprocess_face(self, frame: np.ndarray, face_box: tuple) -> np.ndarray:
        """
        Preprocess face region for embedding extraction.
        face_box: (x, y, width, height)
        """
        x, y, w, h = face_box
        
        # Extract face region
        face = frame[y:y+h, x:x+w]
        
        # Resize to model input size
        face_resized = cv2.resize(face, self.input_size)
        
        # Normalize to [0, 1] and convert to RGB
        face_rgb = cv2.cvtColor(face_resized, cv2.COLOR_BGR2RGB)
        face_normalized = face_rgb.astype(np.float32) / 255.0
        
        # Normalize to [-1, 1] (common for face recognition models)
        face_normalized = (face_normalized - 0.5) / 0.5
        
        # Add batch dimension
        face_batch = np.expand_dims(face_normalized, axis=0)
        
        # Transpose to CHW format if needed
        face_batch = np.transpose(face_batch, (0, 3, 1, 2))
        
        return face_batch
    
    def extract_embedding(self, frame: np.ndarray, face_box: tuple) -> Optional[np.ndarray]:
        """
        Extract face embedding from frame.
        Returns 512-dimensional numpy array or None.
        """
        try:
            # Preprocess face
            face_input = self.preprocess_face(frame, face_box)
            
            if self.model_loaded:
                # Use actual ONNX model
                input_name = self.session.get_inputs()[0].name
                output = self.session.run(None, {input_name: face_input})
                embedding = output[0][0]
            else:
                # Prototype: Generate deterministic embedding based on face region
                # This is NOT secure for production - only for prototype testing
                face_region = frame[face_box[1]:face_box[1]+face_box[3], 
                                   face_box[0]:face_box[0]+face_box[2]]
                face_gray = cv2.cvtColor(face_region, cv2.COLOR_BGR2GRAY)
                face_resized = cv2.resize(face_gray, (64, 64))
                
                # Create a deterministic hash-like embedding
                # In production, this MUST be replaced with actual face recognition model
                np.random.seed(int(np.sum(face_resized) % 1000000))
                embedding = np.random.randn(self.embedding_dim).astype(np.float32)
                embedding = embedding / np.linalg.norm(embedding)  # Normalize
            
            # Normalize embedding
            embedding = embedding / np.linalg.norm(embedding)
            
            return embedding
            
        except Exception as e:
            print(f"Error extracting embedding: {e}")
            return None
    
    def extract_embedding_from_detection(self, frame: np.ndarray, detection_result: dict) -> Optional[np.ndarray]:
        """
        Extract embedding from MediaPipe or other detection result.
        detection_result should contain 'bbox' or 'landmarks'.
        """
        if 'bbox' in detection_result:
            x, y, w, h = detection_result['bbox']
            return self.extract_embedding(frame, (x, y, w, h))
        elif 'landmarks' in detection_result:
            # Extract bounding box from landmarks
            landmarks = detection_result['landmarks']
            xs = [lm.x for lm in landmarks]
            ys = [lm.y for lm in landmarks]
            
            x = int(min(xs) * frame.shape[1])
            y = int(min(ys) * frame.shape[0])
            w = int((max(xs) - min(xs)) * frame.shape[1])
            h = int((max(ys) - min(ys)) * frame.shape[0])
            
            return self.extract_embedding(frame, (x, y, w, h))
        
        return None

