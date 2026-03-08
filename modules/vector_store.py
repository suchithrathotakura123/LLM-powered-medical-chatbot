"""
Vector store module using FAISS for efficient similarity search
"""
import faiss
import pickle
import numpy as np
from pathlib import Path
from typing import List, Dict, Tuple
import sys
sys.path.append(str(Path(__file__).parent.parent))
from config import (
    FAISS_INDEX_PATH, 
    FAISS_METADATA_PATH, 
    FAISS_INDEX_TYPE,
    EMBEDDING_DIMENSION
)


class VectorStore:
    """FAISS-based vector store for medical knowledge"""
    
    def __init__(self, dimension: int = None):
        self.dimension = dimension or EMBEDDING_DIMENSION
        self.index = None
        self.metadata = []  # Store text and metadata for each vector
        self.index_path = FAISS_INDEX_PATH
        self.metadata_path = FAISS_METADATA_PATH
    
    def create_index(self, use_cosine: bool = True):
        """Create a new FAISS index"""
        if use_cosine:
            # For cosine similarity, use inner product with normalized vectors
            self.index = faiss.IndexFlatIP(self.dimension)
        else:
            # For L2 distance
            self.index = faiss.IndexFlatL2(self.dimension)
        self.metadata = []
        print(f"✓ Created FAISS index (dimension: {self.dimension})")
    
    def add_vectors(self, embeddings: np.ndarray, texts: List[str], metadata: List[Dict] = None):
        """
        Add vectors to the index
        
        Args:
            embeddings: numpy array of embeddings (n_vectors, dimension)
            texts: List of text strings
            metadata: Optional list of metadata dicts
        """
        if self.index is None:
            self.create_index()
        
        # Normalize for cosine similarity
        faiss.normalize_L2(embeddings)
        
        # Add to index
        self.index.add(embeddings.astype('float32'))
        
        # Store metadata
        for i, text in enumerate(texts):
            meta = metadata[i] if metadata and i < len(metadata) else {}
            self.metadata.append({
                "text": text,
                "index": len(self.metadata),
                **meta
            })
        
        print(f"✓ Added {len(texts)} vectors to index (total: {self.index.ntotal})")
    
    def search(self, query_embedding: np.ndarray, k: int = 5) -> List[Dict]:
        """
        Search for similar vectors
        
        Args:
            query_embedding: Query embedding vector (1, dimension)
            k: Number of results to return
            
        Returns:
            List of results with text, score, and metadata
        """
        if self.index is None or self.index.ntotal == 0:
            return []
        
        # Normalize query vector
        query_embedding = query_embedding.reshape(1, -1).astype('float32')
        faiss.normalize_L2(query_embedding)
        
        # Search
        scores, indices = self.index.search(query_embedding, min(k, self.index.ntotal))
        
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < len(self.metadata):
                result = {
                    "text": self.metadata[idx]["text"],
                    "score": float(score),
                    "metadata": {k: v for k, v in self.metadata[idx].items() if k != "text"}
                }
                results.append(result)
        
        return results
    
    def save(self):
        """Save index and metadata to disk"""
        if self.index is not None:
            # Save FAISS index
            faiss.write_index(self.index, str(self.index_path))
            
            # Save metadata
            with open(self.metadata_path, "wb") as f:
                pickle.dump(self.metadata, f)
            
            print(f"✓ Saved vector store to {self.index_path}")
    
    def load(self) -> bool:
        """Load index and metadata from disk"""
        try:
            if self.index_path.exists() and self.metadata_path.exists():
                # Load FAISS index
                self.index = faiss.read_index(str(self.index_path))
                
                # Load metadata
                with open(self.metadata_path, "rb") as f:
                    self.metadata = pickle.load(f)
                
                # Infer dimension from index
                self.dimension = self.index.d
                
                print(f"✓ Loaded vector store ({self.index.ntotal} vectors)")
                return True
            else:
                print("✗ Vector store files not found")
                return False
        except Exception as e:
            print(f"✗ Error loading vector store: {e}")
            return False
    
    def get_stats(self) -> Dict:
        """Get statistics about the vector store"""
        return {
            "total_vectors": self.index.ntotal if self.index else 0,
            "dimension": self.index.d if self.index else self.dimension,
            "index_path": str(self.index_path),
            "metadata_path": str(self.metadata_path)
        }

