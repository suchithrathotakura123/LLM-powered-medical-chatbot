"""
Script to build the knowledge base from medical datasets
Run this once to download and process all medical data
"""
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent))
from modules.data_processor import DataProcessor
from modules.rag import RAGPipeline

def main():
    print("=" * 60)
    print("Medical Chatbot - Knowledge Base Builder")
    print("=" * 60)
    
    # Initialize components
    processor = DataProcessor()
    rag = RAGPipeline()
    
    # Step 1: Download datasets
    print("\n[Step 1/3] Downloading medical datasets...")
    print("-" * 60)
    downloaded = processor.download_medical_datasets()
    print(f"✓ Downloaded {len(downloaded)} datasets")
    
    # Step 2: Process data
    print("\n[Step 2/3] Processing data...")
    print("-" * 60)
    documents = processor.process_all_data()
    
    if not documents:
        print("✗ No documents processed. Exiting.")
        sys.exit(1)
    
    print(f"✓ Processed {len(documents)} documents")
    
    # Step 3: Build knowledge base
    print("\n[Step 3/3] Building knowledge base...")
    print("-" * 60)
    rag.build_knowledge_base(documents)
    
    # Print stats
    stats = rag.get_stats()
    print("\n" + "=" * 60)
    print("Knowledge Base Statistics")
    print("=" * 60)
    print(f"Total vectors: {stats['vector_store']['total_vectors']}")
    print(f"Embedding model: {stats['embedding_model']}")
    print(f"LLM model: {stats['llm_model']}")
    print("=" * 60)
    print("✓ Knowledge base built successfully!")
    print("=" * 60)

if __name__ == "__main__":
    main()

