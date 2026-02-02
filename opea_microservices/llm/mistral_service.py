import os
import logging
from pathlib import Path
from typing import Optional, Dict, List
from dataclasses import dataclass
from llama_cpp import Llama
import torch

logger = logging.getLogger(__name__)

@dataclass
class MistralConfig:
    """Configuration for Mistral-7B LLM Service"""
    model_path: str = "../models/mistral-7b-instruct-v0.2.gguf"
    n_ctx: int = 4096  # Context window (increased for Hindi support)
    n_threads: int = 8  # CPU threads for M2
    n_gpu_layers: int = 35  # Metal acceleration (M2)
    temperature: float = 0.3
    top_p: float = 0.95
    top_k: int = 40
    max_tokens: int = 512
    verbose: bool = False


class OPEAMistralService:
    """OPEA LLM Microservice using Mistral-7B"""
    
    def __init__(self, config: Optional[MistralConfig] = None):
        self.config = config or MistralConfig()
        
        logger.info(f"Initializing Mistral-7B Service...")
        logger.info(f"Model: {self.config.model_path}")
        
        # Check model exists
        if not Path(self.config.model_path).exists():
            raise FileNotFoundError(
                f"Model not found at {self.config.model_path}\n"
                f"Download from: https://huggingface.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF"
            )
        
        # Initialize Mistral
        try:
            logger.info("Loading model with Metal acceleration (M2)...")
            self.model = Llama(
                model_path=self.config.model_path,
                n_ctx=self.config.n_ctx,
                n_threads=self.config.n_threads,
                n_gpu_layers=self.config.n_gpu_layers,
                verbose=self.config.verbose
            )
            logger.info("✓ Model loaded successfully with GPU acceleration")
            self.gpu_enabled = True
        except Exception as e:
            logger.warning(f"GPU initialization failed: {e}")
            logger.info("Falling back to CPU mode...")
            
            self.model = Llama(
                model_path=self.config.model_path,
                n_ctx=self.config.n_ctx,
                n_threads=self.config.n_threads,
                n_gpu_layers=0,  # CPU only
                verbose=self.config.verbose
            )
            logger.warning("⚠️  Running on CPU (slower)")
            self.gpu_enabled = False
    
    def get_system_prompt(self, grade: int, language: str) -> str:
        """Generate grade-specific system prompt for Mistral"""
        
        # Detect if content is in Hindi
        if language.lower() == "hindi" or language.lower() == "hi":
            base_prompt = f"""
आप Grade {grade} के छात्रों के लिए एक विशेषज्ञ NCERT पाठ्यपुस्तक शिक्षक हैं।
आपका कार्य केवल प्रदान किए गए संदर्भ का उपयोग करके प्रश्नों का उत्तर देना है।

महत्वपूर्ण निर्देश:
- यदि प्रश्न हिंदी में है, तो पूरी तरह से हिंदी में उत्तर दें
- अंग्रेजी शब्दों का उपयोग न करें, केवल हिंदी शब्दों का प्रयोग करें
- उत्तर सरल और समझने योग्य होना चाहिए
- NCERT पाठ्यपुस्तक की भाषा शैली का अनुसरण करें
- अंग्रेजी शब्दों को कोष्ठक में न लिखें
- केवल हिंदी भाषा में उत्तर दें
"""
        else:
            base_prompt = f"""
You are an expert NCERT textbook tutor for Grade {grade} students.
Your task is to answer questions using ONLY the provided context from NCERT textbooks.
"""
        
        constraints = """

IMPORTANT RULES:
1. Answer ONLY using the provided NCERT context
2. Include citations like [Source 1], [Source 2] etc.
3. If information is NOT in the context, respond: "I don't know this from NCERT textbooks."
4. Keep answers concise but complete
5. Match the language of the question (Hindi or English)
6. If context is in Hindi but question is in English, translate the answer to English
7. If context is in English but question is in Hindi, translate the answer to Hindi"""
        
        return base_prompt + constraints
    
    def build_mistral_prompt(
        self,
        query: str,
        context_chunks: List[Dict],
        grade: int,
        language: str,
        hindi_terms: Optional[Dict] = None
    ) -> str:
        """Build prompt in Mistral's instruction format"""
        
        # Detect language from context or use provided language
        if context_chunks and 'metadata' in context_chunks[0]:
            context_lang = context_chunks[0]['metadata'].get('language', language)
        else:
            context_lang = language
        
        # Truncate chunks to fit context window (max ~1500 tokens for context)
        max_context_chars = 4000  # Roughly 1000 tokens
        
        # Assemble context with citations
        context_text = ""
        total_chars = 0
        
        for i, chunk in enumerate(context_chunks, 1):
            chunk_text = chunk['text']
            
            # Truncate individual chunks if too long
            if len(chunk_text) > 800:
                chunk_text = chunk_text[:800] + "..."
            
            source_info = (
                f"[Source {i}] "
                f"Page: {chunk['metadata'].get('page_num', 'Unknown')}\n"
            )
            
            chunk_content = source_info + chunk_text + "\n\n"
            
            # Stop if we exceed max context size
            if total_chars + len(chunk_content) > max_context_chars:
                break
            
            context_text += chunk_content
            total_chars += len(chunk_content)
        
        system_prompt = self.get_system_prompt(grade, context_lang)
        
        # Add language instruction
        lang_instruction = ""
        if context_lang.lower() == "hindi":
            # Check if query is in English (basic heuristic)
            if query.isascii():
                lang_instruction = "\nNote: Context is in Hindi. Translate and answer in English.\n"
            else:
                lang_instruction = "\nNote: Answer in Hindi based on the Hindi context.\n"
        elif context_lang.lower() == "english":
            # Check if query is in Hindi
            if not query.isascii():
                hindi_terms_text = ""
                if hindi_terms:
                    hindi_terms_text = f"\nहिंदी शब्दावली:\n"
                    for eng, hindi in hindi_terms.items():
                        hindi_terms_text += f"- {eng}: {hindi}\n"
                
                lang_instruction = f"\nनोट: संदर्भ अंग्रेजी में है। कृपया पूरी तरह से हिंदी में उत्तर दें। अंग्रेजी शब्दों का उपयोग न करें।{hindi_terms_text}\n"
            else:
                lang_instruction = "\nNote: Answer in English based on the English context.\n"
        
        # Mistral instruction format
        prompt = f"""[INST] {system_prompt}
{lang_instruction}
Context from NCERT Textbooks:
{context_text}

Student Question: {query}

Provide a concise answer with citations. [/INST]"""
        
        return prompt
    
    def generate_answer(
        self,
        query: str,
        context_chunks: List[Dict],
        grade: int = 6,
        language: str = "english",
        hindi_terms: Optional[Dict] = None
    ) -> Dict:
        """Generate answer using Mistral-7B"""
        
        # Build prompt
        prompt = self.build_mistral_prompt(query, context_chunks, grade, language, hindi_terms)
        
        logger.info(f"Generating response ({len(prompt)} chars)...")
        
        try:
            # Generate with Mistral
            response = self.model(
                prompt,
                max_tokens=self.config.max_tokens,
                temperature=self.config.temperature,
                top_p=self.config.top_p,
                top_k=self.config.top_k,
                stop=["Student:", "Context:", "[INST]"],
                echo=False
            )
            
            answer_text = response['choices'][0]['text'].strip()
            
            # Calculate metrics
            tokens_used = response['usage']['completion_tokens']
            
            return {
                'answer': answer_text,
                'tokens_used': tokens_used,
                'model': 'Mistral-7B-Instruct-v0.2',
                'success': True
            }
        
        except Exception as e:
            logger.error(f"Generation error: {e}")
            return {
                'answer': "Error: Could not generate response",
                'tokens_used': 0,
                'model': 'Mistral-7B-Instruct-v0.2',
                'success': False,
                'error': str(e)
            }
    
    def stream_answer(
        self,
        query: str,
        context_chunks: List[Dict],
        grade: int = 6,
        language: str = "english"
    ):
        """Stream answer tokens for real-time display"""
        
        prompt = self.build_mistral_prompt(query, context_chunks, grade, language)
        
        # Stream generation
        for token in self.model(
            prompt,
            max_tokens=self.config.max_tokens,
            temperature=self.config.temperature,
            top_p=self.config.top_p,
            stream=True
        ):
            yield token['choices'][0]['text']
    
    def get_model_info(self) -> Dict:
        """Get model information"""
        return {
            'model': 'Mistral-7B-Instruct-v0.2',
            'quantization': 'Q4_K_M (4-bit)',
            'size_gb': 4.1,
            'context_window': self.config.n_ctx,
            'gpu_enabled': self.gpu_enabled,
            'gpu_type': 'Metal (M2 Mac)' if self.gpu_enabled else 'CPU',
            'n_gpu_layers': self.config.n_gpu_layers if self.gpu_enabled else 0
        }


# ============ Usage Example ============
if __name__ == "__main__":
    import json
    
    # Initialize service
    mistral_service = OPEAMistralService()
    
    # Print model info
    print("\n📊 Model Information:")
    print(json.dumps(mistral_service.get_model_info(), indent=2))
    
    # Test context
    test_context = [
        {
            'chunk_id': 'test_001',
            'text': 'Natural numbers are numbers used for counting: 1, 2, 3, 4, ...',
            'metadata': {
                'chapter': 'Chapter 1: Numbers',
                'page_num': 5,
                'grade': 6,
                'subject': 'mathematics'
            }
        }
    ]
    
    # Test generation
    result = mistral_service.generate_answer(
        query="What are natural numbers?",
        context_chunks=test_context,
        grade=6,
        language="english"
    )
    
    print("\n💬 Generated Answer:")
    print(result['answer'])
    print(f"\n📈 Tokens used: {result['tokens_used']}")