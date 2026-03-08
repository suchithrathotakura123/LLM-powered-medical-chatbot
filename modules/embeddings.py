"""
Embeddings module for generating vector embeddings
"""
from sentence_transformers import SentenceTransformer
from typing import List
import torch
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))
from config import EMBEDDING_MODEL_NAME, EMBEDDING_DEVICE, EMBEDDING_DIMENSION


class EmbeddingGenerator:
    """Generate embeddings for text using sentence transformers"""
    
    def __init__(self, model_name: str = None):
        self.model_name = model_name or EMBEDDING_MODEL_NAME
        self.device = EMBEDDING_DEVICE
        print(f"Loading embedding model: {self.model_name}...")
        self.model = SentenceTransformer(self.model_name, device=self.device)
        print(f"✓ Embedding model loaded on {self.device}")
    
    def encode(self, texts: List[str], batch_size: int = 32) -> List[List[float]]:
        """
        Generate embeddings for a list of texts
        
        Args:
            texts: List of text strings
            batch_size: Batch size for processing
            
        Returns:
            List of embedding vectors
        """
        if not texts:
            return []
        
        # Handle single text
        if isinstance(texts, str):
            texts = [texts]
        
        embeddings = self.model.encode(
            texts,
            batch_size=batch_size,
            show_progress_bar=len(texts) > 100,
            convert_to_numpy=True
        )
        
        return embeddings.tolist()
    
    def encode_single(self, text: str) -> List[float]:
        """Generate embedding for a single text"""
        return self.encode([text])[0]
    
    def get_dimension(self) -> int:
        """Get the dimension of embeddings"""
        return self.model.get_sentence_embedding_dimension()

