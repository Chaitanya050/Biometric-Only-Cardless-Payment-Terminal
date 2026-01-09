"""
Biometric Service - FAISS-based face matching
"""

import numpy as np
import faiss
from typing import Optional, Tuple
import pickle
import os

class BiometricService:
    """
    Handles face embedding matching using FAISS.
    Maintains in-memory index for fast similarity search.
    """
    
    def __init__(self, embedding_dim: int = 512):
        self.embedding_dim = embedding_dim
        self.index = faiss.IndexFlatL2(embedding_dim)  # L2 distance
        self.template_map = {}  # template_id -> index position
        self.reverse_map = {}  # index position -> template_id
        
    def add_template(self, template_id: str, embedding: np.ndarray):
        """Add a biometric template to the index"""
        if embedding.shape[0] != self.embedding_dim:
            raise ValueError(f"Embedding dimension mismatch: expected {self.embedding_dim}, got {embedding.shape[0]}")
        
        # Normalize embedding for cosine similarity (using L2)
        embedding = embedding.reshape(1, -1).astype(np.float32)
        faiss.normalize_L2(embedding)
        
        # Add to index
        index_pos = self.index.ntotal
        self.index.add(embedding)
        
        # Update maps
        self.template_map[template_id] = index_pos
        self.reverse_map[index_pos] = template_id
        
    def search(self, query_embedding: np.ndarray, threshold: float = 0.7, k: int = 1) -> Optional[Tuple[str, float]]:
        """
        Search for matching face.
        Returns (template_id, confidence) if match found, else None.
        """
        if self.index.ntotal == 0:
            return None
        
        # Normalize query embedding
        query = query_embedding.reshape(1, -1).astype(np.float32)
        faiss.normalize_L2(query)
        
        # Search
        distances, indices = self.index.search(query, k)
        
        if len(distances[0]) > 0:
            distance = float(distances[0][0])
            # Convert L2 distance to similarity (1 - normalized_distance)
            # For normalized vectors, distance range is [0, 2]
            similarity = 1.0 - (distance / 2.0)
            
            if similarity >= threshold:
                index_pos = int(indices[0][0])
                template_id = self.reverse_map.get(index_pos)
                return (template_id, similarity)
        
        return None
    
    def remove_template(self, template_id: str):
        """Remove a template from index (for prototype, we'll mark as inactive)"""
        # Note: FAISS doesn't support deletion easily, so we mark as inactive in DB
        # For production, use IndexIDMap or rebuild index
        pass
    
    def get_index_size(self) -> int:
        """Get number of templates in index"""
        return self.index.ntotal

