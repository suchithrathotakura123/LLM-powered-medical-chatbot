"""
RAG (Retrieval-Augmented Generation) module
Combines vector search with LLM generation
"""
from typing import List, Dict, Optional
import numpy as np
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))
from modules.embeddings import EmbeddingGenerator
from modules.vector_store import VectorStore
from modules.llm import MedicalLLM
from config import TOP_K_RESULTS, SIMILARITY_THRESHOLD, MAX_CONTEXT_LENGTH


class RAGPipeline:
    """Complete RAG pipeline for medical question answering"""
    
    def __init__(self):
        print("Initializing RAG pipeline...")
        self.embedding_generator = EmbeddingGenerator()
        self.vector_store = VectorStore(dimension=self.embedding_generator.get_dimension())
        self.llm = MedicalLLM()
        
        # Try to load existing vector store
        if not self.vector_store.load():
            print("No existing vector store found. Please build the knowledge base first.")
        
        print("✓ RAG pipeline initialized")
    
    def query(self, question: str, top_k: int = None, use_llm: bool = True) -> Dict:
        """
        Answer a medical question using RAG
        
        Args:
            question: User's question
            top_k: Number of context chunks to retrieve
            use_llm: Whether to use LLM for generation (False returns only retrieved context)
            
        Returns:
            Dictionary with answer, context, and metadata
        """
        top_k = top_k or TOP_K_RESULTS
        
        # Check if vector store is loaded
        if self.vector_store.index is None or self.vector_store.index.ntotal == 0:
            return {
                "answer": "The knowledge base is not yet built. Please build it first.",
                "context": [],
                "sources": [],
                "error": "vector_store_empty"
            }
        
        # Step 1: Generate embedding for the question
        question_embedding = np.array(self.embedding_generator.encode_single(question))
        
        # Step 2: Search for similar content
        search_results = self.vector_store.search(question_embedding, k=top_k)
        
        # Filter by similarity threshold
        filtered_results = [
            r for r in search_results 
            if r["score"] >= SIMILARITY_THRESHOLD
        ]
        
        if not filtered_results:
            # If no good matches, use top result anyway
            filtered_results = search_results[:1] if search_results else []
        
        # Extract context texts and limit total length
        context_texts = []
        total_length = 0
        for r in filtered_results:
            text = r["text"]
            if total_length + len(text) <= MAX_CONTEXT_LENGTH:
                context_texts.append(text)
                total_length += len(text)
            else:
                # Add partial if there's meaningful space left
                remaining = MAX_CONTEXT_LENGTH - total_length
                if remaining > 50:
                    context_texts.append(text[:remaining] + "...")
                break
        
        sources = [r.get("metadata", {}).get("source", "unknown") for r in filtered_results[:len(context_texts)]]
        
        # Step 3: Generate answer using LLM
        if use_llm and context_texts:
            answer = self.llm.generate_response(question, context_texts)
        elif context_texts:
            # Just return the top context if LLM is disabled
            answer = context_texts[0]
        else:
            answer = "I couldn't find relevant information in the knowledge base. Please consult a healthcare professional for medical advice."
        
        # Add medical disclaimer
        disclaimer = "\n\n⚠️ Disclaimer: This information is for educational purposes only and is not a substitute for professional medical advice, diagnosis, or treatment. Always consult qualified healthcare providers for medical concerns."
        answer = answer + disclaimer
        
        return {
            "answer": answer,
            "context": context_texts,
            "sources": list(set(sources)),
            "similarity_scores": [r["score"] for r in filtered_results]
        }
    
    def build_knowledge_base(self, documents: List[Dict]):
        """
        Build the knowledge base from documents
        
        Args:
            documents: List of document dicts with 'text' and optional metadata
        """
        print(f"Building knowledge base from {len(documents)} documents...")
        
        # Extract texts
        texts = [doc["text"] for doc in documents]
        metadata = [
            {k: v for k, v in doc.items() if k != "text"}
            for doc in documents
        ]
        
        # Generate embeddings in batches
        print("Generating embeddings...")
        embeddings = self.embedding_generator.encode(texts, batch_size=32)
        embeddings_array = np.array(embeddings).astype('float32')
        
        # Add to vector store
        print("Adding to vector store...")
        self.vector_store.add_vectors(embeddings_array, texts, metadata)
        
        # Save vector store
        self.vector_store.save()
        
        print(f"✓ Knowledge base built with {len(documents)} documents")
    
    def get_stats(self) -> Dict:
        """Get statistics about the RAG system"""
        return {
            "vector_store": self.vector_store.get_stats(),
            "embedding_model": self.embedding_generator.model_name,
            "llm_model": self.llm.model_name
        }

