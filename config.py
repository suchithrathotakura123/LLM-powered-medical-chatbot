"""
Configuration file for the medical chatbot backend
"""
import os
from pathlib import Path

# Base paths
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
VECTOR_STORE_DIR = BASE_DIR / "vector_store"
MODELS_DIR = BASE_DIR / "models"
UPLOAD_DIR = BASE_DIR / "uploads"

# Create directories if they don't exist
for dir_path in [DATA_DIR, RAW_DATA_DIR, PROCESSED_DATA_DIR, VECTOR_STORE_DIR, MODELS_DIR, UPLOAD_DIR]:
    dir_path.mkdir(parents=True, exist_ok=True)

# File upload configuration
ALLOWED_EXTENSIONS = {'pdf', 'txt', 'text', 'md'}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

# Flask configuration
FLASK_HOST = "0.0.0.0"
FLASK_PORT = 5000
FLASK_DEBUG = True
CORS_ORIGINS = ["http://localhost:3000", "http://127.0.0.1:3000"]

# Embedding model configuration
EMBEDDING_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
EMBEDDING_DIMENSION = 384
EMBEDDING_DEVICE = "cpu"  # Use "cuda" if GPU available

# LLM configuration
# Using a smaller, efficient model for CPU
# Options: "TinyLlama/TinyLlama-1.1B-Chat-v1.0" (very fast, CPU-friendly)
#          "microsoft/phi-2" (better quality, needs more RAM)
#          "gpt2" (fallback, always works)
LLM_MODEL_NAME = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"
LLM_DEVICE = "cpu"  # Use "cuda" if GPU available
MAX_NEW_TOKENS = 256  # Reduced for faster generation (still good quality)
TEMPERATURE = 0.7
USE_GREEDY_DECODING = True  # Faster than sampling

# RAG configuration
TOP_K_RESULTS = 3  # Reduced from 5 for faster retrieval (still good context)
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50
SIMILARITY_THRESHOLD = 0.4  # Slightly lower to get more results
MAX_CONTEXT_LENGTH = 800  # Limit total context length for faster processing

# FAISS configuration
FAISS_INDEX_TYPE = "L2"  # or "cosine"
FAISS_INDEX_PATH = VECTOR_STORE_DIR / "medical_knowledge.faiss"
FAISS_METADATA_PATH = VECTOR_STORE_DIR / "medical_knowledge_metadata.pkl"

# Kaggle configuration
KAGGLE_USERNAME = "raashishaggarwal"
KAGGLE_KEY = "82e5090b91c3da5669ffd7ce1fb44f47"

# API endpoints
API_PREFIX = "/api/v1"

