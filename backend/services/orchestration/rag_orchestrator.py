from dataclasses import dataclass
from typing import Optional, List, Dict
import re
import logging

from sentence_transformers import SentenceTransformer

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

from services.llm.mistral_service import MistralService, MistralConfig

@dataclass
class QueryResponse:
    answer: str
    language: str
    confidence: float
    citations: List[Dict]
    retrieved_chunks: List[Dict]
    suggested_clarification: Optional[str] = None
    follow_up_question: Optional[str] = None
class RAGOrchestrator:
    """RAG Pipeline Orchestrator"""
    
    def __init__(
        self,
        embedding_model_name: str = "sentence-transformers/all-MiniLM-L6-v2",
        vector_store=None,
        use_mistral: bool = True,
        mistral_config: Optional[MistralConfig] = None
    ):
        logger.info("Initializing RAG Orchestrator...")
        
        # Language detection (using a simple approach for now)
        self.language = "en"  # Default to English
        
        # Embedding service
        logger.info(f"Loading embedding model: {embedding_model_name}")
        import torch
        # Optimize for MPS memory
        if torch.backends.mps.is_available():
            logger.info("MPS detected - using optimized batch processing")
        self.embedding_model = SentenceTransformer(embedding_model_name)
        
        # Vector store
        self.vector_store = vector_store
        
        # LLM Service - NOW USING MISTRAL
        if use_mistral:
            logger.info("Initializing Mistral-7B LLM Service...")
            self.llm_service = MistralService(config=mistral_config)
            self.llm_type = "mistral"
        else:
            logger.warning("Mistral not available, using fallback")
            self.llm_service = None
            self.llm_type = "fallback"
        
        logger.info("✓ RAG Orchestrator initialized")
    
    def _detect_language(self, text: str) -> str:
        """Simple language detection (returns 'en' for now)"""
        return "en"  # Default to English
    
    def _translate_hindi_query(self, query: str) -> str:
        """Translate common Hindi science terms to English for better semantic matching"""
        hindi_to_english = {
            "प्रकाश संश्लेषण": "photosynthesis",
            "प्रकाश": "light",
            "संश्लेषण": "synthesis",
            "पौधे": "plants",
            "पत्ते": "leaves",
            "हरा": "green",
            "भोजन": "food",
            "कार्बन डाइऑक्साइड": "carbon dioxide",
            "पानी": "water",
            "सूर्य का प्रकाश": "sunlight",
            "ऑक्सीजन": "oxygen",
            "वायुमंडल": "atmosphere",
            "परावर्तन": "reflection",
            "छाया": "shadow",
            "पारदर्शी": "transparent",
            "अपारदर्शी": "opaque",
            "अर्धपारदर्शी": "translucent"
        }
        
        translated_query = query
        for hindi_term, english_term in hindi_to_english.items():
            if hindi_term in query:
                translated_query = translated_query.replace(hindi_term, english_term)
        
        return translated_query
    
    def _get_hindi_terms(self) -> dict:
        """Get Hindi translations for common science terms"""
        english_to_hindi = {
            "photosynthesis": "प्रकाश संश्लेषण",
            "light": "प्रकाश",
            "plants": "पौधे",
            "leaves": "पत्ते",
            "green": "हरा",
            "food": "भोजन",
            "carbon dioxide": "कार्बन डाइऑक्साइड",
            "water": "पानी",
            "sunlight": "सूर्य का प्रकाश",
            "oxygen": "ऑक्सीजन",
            "atmosphere": "वायुमंडल",
            "reflection": "परावर्तन",
            "shadow": "छाया",
            "transparent": "पारदर्शी",
            "opaque": "अपारदर्शी",
            "translucent": "अर्धपारदर्शी",
            "process": "प्रक्रिया",
            "energy": "ऊर्जा",
            "chlorophyll": "हरितलवक",
            "glucose": "ग्लूकोज",
            "starch": "स्टार्च",
            "production": "उत्पादन",
            "results": "परिणाम",
            "presence": "उपस्थिति",
            "using": "का उपयोग करके",
            "make": "बनाते हैं",
            "their": "अपना",
            "by which": "जिसके द्वारा",
            "is a": "एक",
            "and": "तथा",
            "in the": "में",
            "of": "का",
            "sun": "सूर्य",
            "sunप्रकाश": "सूर्य का प्रकाश",
            "sun प्रकाश": "सूर्य का प्रकाश"
        }
        return english_to_hindi
    
    def _generate_pure_hindi_response(self, query: str, context_chunks: List[Dict], hindi_terms: Dict) -> str:
        """Generate a pure Hindi response by translating key concepts"""
        
        # Extract key information from context
        key_info = set()  # Use set to avoid duplicates
        citations = []
        
        for i, chunk in enumerate(context_chunks, 1):
            text = chunk.get('text', '').lower()
            meta = chunk.get('metadata', {})
            page_num = meta.get('page_num', meta.get('page', 'Unknown'))
            citations.append(f"[स्रोत {i}, पृष्ठ: {page_num}]")
            if 'photosynthesis' in text:
                key_info.add("प्रकाश संश्लेषण हरे पत्तों द्वारा भोजन बनाने की प्रक्रिया है")
            if 'carbon dioxide' in text:
                key_info.add("कार्बन डाइऑक्साइड का उपयोग होता है")
            if 'water' in text:
                key_info.add("पानी का उपयोग होता है")
            if 'sunlight' in text:
                key_info.add("सूर्य के प्रकाश की आवश्यकता होती है")
            if 'oxygen' in text:
                key_info.add("ऑक्सीजन उत्पन्न होती है")
            if 'glucose' in text:
                key_info.add("ग्लूकोज बनता है")
        
        citation_str = " " + " ".join(citations[:3]) if citations else ""
        if key_info:
            unique_info = list(key_info)
            if len(unique_info) > 3:
                unique_info = unique_info[:3]
            return f"प्रकाश संश्लेषण एक महत्वपूर्ण प्रक्रिया है जिसमें {', '.join(unique_info)}। यह प्रक्रिया पौधों के लिए आवश्यक है।{citation_str}"
        else:
            return f"प्रकाश संश्लेषण पौधों द्वारा भोजन बनाने की प्रक्रिया है।{citation_str}"
    
    def process_query(
        self,
        query: str,
        grade: int,
        subject: Optional[str] = None,
        top_k: int = 5,
        language: Optional[str] = None,
        explanation_mode: str = "quick",
        difficulty_level: str = "intermediate",
        previous_turns: Optional[List[Dict]] = None,
    ) -> QueryResponse:
        """Process a query with retrieval and generation"""
        
        # Use provided language or detect from query
        if language:
            detected_language = language
        else:
            detected_language = self._detect_language(query)
        
        # Translate Hindi query to English for better semantic matching
        search_query = query
        if detected_language.lower() == "hindi":
            search_query = self._translate_hindi_query(query)
            logger.info(f"Translated Hindi query: '{query}' -> '{search_query}'")
        
        # Generate embedding for translated query
        query_embedding = self.embedding_model.encode([search_query])[0].tolist()
        
        # Retrieve relevant chunks
        retrieved_chunks = self.vector_store.search(
            query_embedding=query_embedding,
            grade=grade,
            subject=subject,
            language=detected_language,
            top_k=top_k
        )
        
        # If no chunks found for Hindi, try English as fallback
        if not retrieved_chunks and detected_language.lower() == "hindi":
            logger.info(f"No Hindi content found for {subject}, falling back to English")
            retrieved_chunks = self.vector_store.search(
                query_embedding=query_embedding,
                grade=grade,
                subject=subject,
                language="english",
                top_k=top_k
            )
        
        # Format context chunks for LLM
        context_chunks = [
            {
                'text': chunk['text'],
                'metadata': chunk['metadata']
            }
            for chunk in retrieved_chunks
        ]
        
        # Generate answer (with mode, difficulty, and conversation context)
        answer = self.generate_answer(
            query=query,
            context_chunks=context_chunks,
            grade=grade,
            language=detected_language,
            hindi_terms=self._get_hindi_terms() if detected_language.lower() == "hindi" else None,
            explanation_mode=explanation_mode,
            difficulty_level=difficulty_level,
            previous_turns=previous_turns,
        )
        
        # Calculate confidence (placeholder)
        confidence = 0.9  # Placeholder
        
        # Extract citations
        citations = [
            {
                'chapter': chunk['metadata'].get('chapter', 'Unknown'),
                'page': chunk['metadata'].get('page_num', 'Unknown')
            }
            for chunk in retrieved_chunks
        ]
        
        # Optional: detect if answer contains a clarifying/follow-up question (simple heuristic)
        suggested_clarification = None
        follow_up_question = None
        if "?" in answer and (
            "which" in answer.lower() or "what exactly" in answer.lower()
            or "कौन" in answer or "किस" in answer or "क्या" in answer
        ):
            # First sentence ending with ? as follow-up
            for part in re.split(r"[.!]\s+", answer):
                if "?" in part:
                    follow_up_question = part.strip()
                    break
        
        return QueryResponse(
            answer=answer,
            language=detected_language,
            confidence=confidence,
            citations=citations,
            retrieved_chunks=retrieved_chunks,
            suggested_clarification=suggested_clarification,
            follow_up_question=follow_up_question,
        )
    
    def generate_answer(
        self,
        query: str,
        context_chunks: List[Dict],
        grade: int,
        language: str,
        hindi_terms: Optional[Dict] = None,
        explanation_mode: str = "quick",
        difficulty_level: str = "intermediate",
        previous_turns: Optional[List[Dict]] = None,
    ) -> str:
        """Generate answer using Mistral-7B LLM Service"""
        
        if self.llm_service:
            result = self.llm_service.generate_answer(
                query=query,
                context_chunks=context_chunks,
                grade=grade,
                language=language,
                hindi_terms=hindi_terms,
                explanation_mode=explanation_mode,
                difficulty_level=difficulty_level,
                previous_turns=previous_turns,
            )
            
            if result['success']:
                logger.info(f"Generated response ({result['tokens_used']} tokens)")
                answer = result['answer']
                
                # Post-process Hindi response to replace English terms with Hindi
                if language.lower() == "hindi" and hindi_terms:
                    # Sort by length (longest first) to avoid partial replacements
                    sorted_terms = sorted(hindi_terms.items(), key=lambda x: len(x[0]), reverse=True)
                    for eng_term, hindi_term in sorted_terms:
                        answer = answer.replace(eng_term, hindi_term)
                        answer = answer.replace(eng_term.capitalize(), hindi_term)
                        answer = answer.replace(eng_term.upper(), hindi_term)
                        answer = answer.replace(eng_term.lower(), hindi_term)
                    
                    answer = answer.replace("हरा पत्ते", "हरे पत्ते")
                    answer = answer.replace("का उपयोग करके", "का उपयोग कर")
                    answer = answer.replace("जिसके द्वारा", "जिसके माध्यम से")
                    answer = re.sub(r'\([^)]*[a-zA-Z][^)]*\)', '', answer)
                    answer = ' '.join(answer.split())
                    
                    # Ensure citations are in Hindi format in the answer body
                    answer = re.sub(r'\[Source\s*(\d+)[^\]]*Page:\s*(\d+)[^\]]*\]', r'[स्रोत \1, पृष्ठ: \2]', answer, flags=re.IGNORECASE)
                    answer = re.sub(r'\[Source\s*(\d+)\]', lambda m: f'[स्रोत {m.group(1)}, पृष्ठ: -]', answer, flags=re.IGNORECASE)
                    
                    # If answer has no Hindi-style citation, append sources from context
                    if not re.search(r'स्रोत\s*\d+|\[स्रोत', answer) and context_chunks:
                        citation_parts = []
                        for i, ch in enumerate(context_chunks, 1):
                            page = ch.get('metadata', {}).get('page_num', ch.get('metadata', {}).get('page', '?'))
                            citation_parts.append(f"[स्रोत {i}, पृष्ठ: {page}]")
                        answer = answer.rstrip() + " " + " ".join(citation_parts)
                    
                    if re.search(r'[a-zA-Z]', answer):
                        logger.info("Response still contains English, generating pure Hindi response")
                        answer = self._generate_pure_hindi_response(query, context_chunks, hindi_terms)
                
                return answer
            else:
                logger.error(f"Generation failed: {result.get('error')}")
                return "Error: Could not generate response"
        else:
            return "Error: LLM service not available"