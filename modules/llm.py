"""
LLM module for generating responses using local models
"""
from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline
import torch
from typing import List, Dict
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))
from config import LLM_MODEL_NAME, LLM_DEVICE, MAX_NEW_TOKENS, TEMPERATURE, USE_GREEDY_DECODING, MAX_CONTEXT_LENGTH


class MedicalLLM:
    """Local LLM for medical question answering"""
    
    def __init__(self, model_name: str = None):
        self.model_name = model_name or LLM_MODEL_NAME
        self.device = LLM_DEVICE
        self.max_tokens = MAX_NEW_TOKENS
        self.temperature = TEMPERATURE
        
        print(f"Loading LLM model: {self.model_name}...")
        self._load_model()
        print(f"✓ LLM model loaded on {self.device}")
    
    def _load_model(self):
        """Load the language model and tokenizer"""
        try:
            # Try to load as a chat model first
            self.tokenizer = AutoTokenizer.from_pretrained(
                self.model_name,
                trust_remote_code=True
            )
            
            # Add padding token if not present
            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token
            
            # Load model
            self.model = AutoModelForCausalLM.from_pretrained(
                self.model_name,
                torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                device_map="auto" if self.device == "cuda" else None,
                trust_remote_code=True,
                low_cpu_mem_usage=True
            )
            
            if self.device == "cpu":
                self.model = self.model.to(self.device)
            
            # Set model to evaluation mode for faster inference
            self.model.eval()
            
            # Create pipeline for easier generation
            # Use greedy decoding for faster generation if enabled
            self.generator = pipeline(
                "text-generation",
                model=self.model,
                tokenizer=self.tokenizer,
                device=0 if self.device == "cuda" else -1,
                max_new_tokens=self.max_tokens,
                temperature=self.temperature if not USE_GREEDY_DECODING else None,
                do_sample=not USE_GREEDY_DECODING,  # Greedy decoding is faster
                pad_token_id=self.tokenizer.eos_token_id
            )
        except Exception as e:
            print(f"Error loading model {self.model_name}: {e}")
            print("Falling back to a smaller model...")
            # Fallback to a very small model
            self._load_fallback_model()
    
    def _load_fallback_model(self):
        """Load a fallback smaller model"""
        try:
            # Try TinyLlama first
            fallback_model = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"
            self.tokenizer = AutoTokenizer.from_pretrained(fallback_model, trust_remote_code=True)
            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token
            
            self.model = AutoModelForCausalLM.from_pretrained(
                fallback_model,
                torch_dtype=torch.float32,
                trust_remote_code=True,
                low_cpu_mem_usage=True
            )
            self.model = self.model.to(self.device)
        except:
            # Ultimate fallback to GPT-2
            fallback_model = "gpt2"
            self.tokenizer = AutoTokenizer.from_pretrained(fallback_model)
            self.tokenizer.pad_token = self.tokenizer.eos_token
            self.model = AutoModelForCausalLM.from_pretrained(fallback_model)
            self.model = self.model.to(self.device)
        
        self.model.eval()
        
        self.generator = pipeline(
            "text-generation",
            model=self.model,
            tokenizer=self.tokenizer,
            device=-1,
            max_new_tokens=self.max_tokens,
            temperature=self.temperature if not USE_GREEDY_DECODING else None,
            do_sample=not USE_GREEDY_DECODING
        )
    
    def generate_response(self, prompt: str, context: List[str] = None) -> str:
        """
        Generate a response given a prompt and optional context
        
        Args:
            prompt: User's question
            context: List of relevant context texts from RAG
            
        Returns:
            Generated response
        """
        # Limit context length for faster processing
        if context:
            # Truncate context to max length
            limited_context = []
            total_length = 0
            for ctx in context:
                if total_length + len(ctx) > MAX_CONTEXT_LENGTH:
                    # Add partial context if there's room
                    remaining = MAX_CONTEXT_LENGTH - total_length
                    if remaining > 100:  # Only add if meaningful
                        limited_context.append(ctx[:remaining] + "...")
                    break
                limited_context.append(ctx)
                total_length += len(ctx)
            context = limited_context
        
        # Build the full prompt with context (optimized shorter prompts)
        # Use chat format for TinyLlama
        if "TinyLlama" in self.model_name or "Chat" in self.model_name:
            if context:
                # Shorter, more efficient prompt
                context_text = " | ".join(context[:3])  # Join first 3 contexts with separator
                full_prompt = f"""<|system|>
Medical assistant. Answer based on context.<|user|>
Context: {context_text}
Q: {prompt}<|assistant|>
A:"""
            else:
                full_prompt = f"""<|system|>
Medical assistant.<|user|>
Q: {prompt}<|assistant|>
A:"""
        else:
            # Standard format for other models (shorter)
            if context:
                context_text = " | ".join(context[:3])
                full_prompt = f"""Medical assistant. Context: {context_text}
Q: {prompt}
A:"""
            else:
                full_prompt = f"""Medical assistant.
Q: {prompt}
A:"""
        
        try:
            # Use torch inference mode for faster generation
            import torch
            with torch.inference_mode():
                # Generate response with optimized settings
                outputs = self.generator(
                    full_prompt,
                    max_new_tokens=self.max_tokens,
                    temperature=self.temperature if not USE_GREEDY_DECODING else None,
                    do_sample=not USE_GREEDY_DECODING,
                    num_return_sequences=1
                )
            
            generated_text = outputs[0]["generated_text"]
            
            # Extract only the answer part (optimized)
            if "<|assistant|>" in generated_text:
                answer = generated_text.split("<|assistant|>")[-1].strip()
            elif "A:" in generated_text:
                answer = generated_text.split("A:")[-1].strip()
            elif "Answer:" in generated_text:
                answer = generated_text.split("Answer:")[-1].strip()
            else:
                # If no marker, take text after the prompt
                answer = generated_text[len(full_prompt):].strip()
            
            # Remove any remaining prompt markers
            answer = answer.replace("<|assistant|>", "").replace("<|user|>", "").replace("<|system|>", "").strip()
            
            # Clean up the answer
            answer = self._clean_response(answer)
            
            return answer if answer else "I apologize, but I couldn't generate a proper response. Please consult a healthcare professional for medical advice."
        
        except Exception as e:
            print(f"Error generating response: {e}")
            return "I encountered an error while generating a response. Please try again or consult a healthcare professional."
    
    def _clean_response(self, text: str) -> str:
        """Clean and format the generated response"""
        # Remove extra whitespace
        text = " ".join(text.split())
        
        # Remove incomplete sentences at the end
        sentences = text.split(". ")
        if sentences and len(sentences[-1]) < 10:
            sentences = sentences[:-1]
        
        text = ". ".join(sentences)
        if text and not text.endswith((".", "!", "?")):
            text += "."
        
        return text.strip()

