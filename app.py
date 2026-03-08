"""
Flask application for medical chatbot API
"""
from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.utils import secure_filename
import sys
from pathlib import Path
import os
import uuid
sys.path.append(str(Path(__file__).parent))
from config import (
    FLASK_HOST, FLASK_PORT, FLASK_DEBUG, CORS_ORIGINS, API_PREFIX,
    UPLOAD_DIR, ALLOWED_EXTENSIONS, MAX_FILE_SIZE
)
from modules.rag import RAGPipeline
from modules.data_processor import DataProcessor
from modules.file_processor import FileProcessor

app = Flask(__name__)
CORS(app, origins=CORS_ORIGINS)

# Initialize RAG pipeline
rag_pipeline = None

def init_rag():
    """Initialize RAG pipeline"""
    global rag_pipeline
    if rag_pipeline is None:
        rag_pipeline = RAGPipeline()
    return rag_pipeline

@app.route(f"{API_PREFIX}/health", methods=["GET"])
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "healthy", "message": "Medical Chatbot API is running"})

@app.route(f"{API_PREFIX}/chat", methods=["POST"])
def chat():
    """Main chat endpoint"""
    try:
        data = request.get_json()
        question = data.get("question", "").strip()
        
        if not question:
            return jsonify({"error": "Question is required"}), 400
        
        # Initialize RAG if not already done
        rag = init_rag()
        
        # Get response
        result = rag.query(question)
        
        return jsonify({
            "answer": result["answer"],
            "sources": result.get("sources", []),
            "context_count": len(result.get("context", []))
        })
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route(f"{API_PREFIX}/build-knowledge-base", methods=["POST"])
def build_knowledge_base():
    """Build knowledge base from datasets"""
    try:
        rag = init_rag()
        processor = DataProcessor()
        
        # Download datasets
        print("Downloading medical datasets...")
        processor.download_medical_datasets()
        
        # Process data
        print("Processing data...")
        documents = processor.process_all_data()
        
        if not documents:
            return jsonify({"error": "No documents processed"}), 400
        
        # Build knowledge base
        print("Building knowledge base...")
        rag.build_knowledge_base(documents)
        
        stats = rag.get_stats()
        
        return jsonify({
            "message": "Knowledge base built successfully",
            "documents_processed": len(documents),
            "vectors_in_store": stats["vector_store"]["total_vectors"]
        })
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route(f"{API_PREFIX}/stats", methods=["GET"])
def get_stats():
    """Get system statistics"""
    try:
        rag = init_rag()
        stats = rag.get_stats()
        return jsonify(stats)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route(f"{API_PREFIX}/upload", methods=["POST"])
def upload_file():
    """Upload and process PDF/text files"""
    try:
        if 'file' not in request.files:
            return jsonify({"error": "No file provided"}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({"error": "No file selected"}), 400
        
        if not allowed_file(file.filename):
            return jsonify({"error": f"File type not allowed. Allowed types: {', '.join(ALLOWED_EXTENSIONS)}"}), 400
        
        # Check file size
        file.seek(0, os.SEEK_END)
        file_size = file.tell()
        file.seek(0)
        
        if file_size > MAX_FILE_SIZE:
            return jsonify({"error": f"File too large. Maximum size: {MAX_FILE_SIZE / (1024*1024):.1f}MB"}), 400
        
        # Save file with unique name
        filename = secure_filename(file.filename)
        unique_filename = f"{uuid.uuid4().hex}_{filename}"
        file_path = UPLOAD_DIR / unique_filename
        
        file.save(str(file_path))
        
        # Process file
        processor = FileProcessor()
        documents = processor.process_file(file_path, filename)
        
        if not documents:
            os.remove(file_path)
            return jsonify({"error": "Could not extract text from file"}), 400
        
        # Add to knowledge base
        rag = init_rag()
        
        # Generate embeddings and add to vector store
        from modules.embeddings import EmbeddingGenerator
        import numpy as np
        
        embedding_gen = EmbeddingGenerator()
        texts = [doc["text"] for doc in documents]
        metadata = [{k: v for k, v in doc.items() if k != "text"} for doc in documents]
        
        print(f"Processing {len(documents)} chunks from {filename}...")
        embeddings = embedding_gen.encode(texts, batch_size=32)
        embeddings_array = np.array(embeddings).astype('float32')
        
        # Add to existing vector store
        rag.vector_store.add_vectors(embeddings_array, texts, metadata)
        rag.vector_store.save()
        
        # Clean up uploaded file (optional - you might want to keep it)
        # os.remove(file_path)
        
        stats = rag.get_stats()
        
        return jsonify({
            "message": "File uploaded and processed successfully",
            "filename": filename,
            "chunks_processed": len(documents),
            "total_vectors": stats["vector_store"]["total_vectors"]
        })
    
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

@app.route(f"{API_PREFIX}/uploaded-files", methods=["GET"])
def get_uploaded_files():
    """Get list of uploaded files"""
    try:
        files = []
        for file_path in UPLOAD_DIR.glob("*"):
            if file_path.is_file():
                # Extract original filename from unique filename
                parts = file_path.name.split('_', 1)
                original_name = parts[1] if len(parts) > 1 else file_path.name
                files.append({
                    "filename": original_name,
                    "size": file_path.stat().st_size,
                    "uploaded_at": file_path.stat().st_mtime
                })
        
        return jsonify({"files": files})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    print("=" * 50)
    print("Medical Chatbot API")
    print("=" * 50)
    print(f"Starting server on {FLASK_HOST}:{FLASK_PORT}")
    print(f"API prefix: {API_PREFIX}")
    print("=" * 50)
    
    app.run(host=FLASK_HOST, port=FLASK_PORT, debug=FLASK_DEBUG)

