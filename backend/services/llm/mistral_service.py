import os
import re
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


class MistralService:
    """LLM Service using Mistral-7B"""
    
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
    
    def get_system_prompt(
        self,
        grade: int,
        language: str,
        explanation_mode: str = "quick",
        difficulty_level: str = "intermediate",
    ) -> str:
        """Generate grade-specific system prompt for Mistral"""
        
        # Mode instructions (English)
        mode_instructions = {
            "quick": "Give a quick answer: 1-2 short paragraphs with key points and one source citation.",
            "step_by_step": "Give a step-by-step explanation: number each step (1., 2., ...), explain one idea per step, and cite the source for each step where relevant.",
            "example_based": "Give a brief definition first, then 2-3 concrete examples from the context. Cite sources for each example.",
        }
        difficulty_instructions = {
            "beginner": "Use very simple words. Avoid jargon. Explain basic ideas only.",
            "intermediate": "Use clear language with some technical terms; explain them briefly.",
            "advanced": "You may assume the student knows basics. Focus on deeper understanding and connections.",
        }
        mode_instr = mode_instructions.get(explanation_mode, mode_instructions["quick"])
        diff_instr = difficulty_instructions.get(difficulty_level, difficulty_instructions["intermediate"])
        
        # Detect if content is in Hindi
        if language.lower() == "hindi" or language.lower() == "hi":
            base_prompt = f"""
आप Grade {grade} के छात्रों के लिए एक विशेषज्ञ शिक्षक हैं।
आपका कार्य केवल प्रदान किए गए संदर्भ का उपयोग करके प्रश्नों का उत्तर देना है।

महत्वपूर्ण निर्देश:
- यदि प्रश्न हिंदी में है, तो पूरी तरह से हिंदी में उत्तर दें।
- अंग्रेजी शब्दों का उपयोग न करें, केवल हिंदी शब्दों का प्रयोग करें।
- उत्तर के अंदर ही स्रोत उद्धरण अवश्य दें इस प्रकार: [स्रोत 1, पृष्ठ: 54] जहाँ 1 स्रोत क्रमांक है और 54 पृष्ठ संख्या।
- जिस जानकारी को जिस स्रोत से लिया है उसी के अनुसार [स्रोत N, पृष्ठ: X] लिखें।
- उत्तर सरल और समझने योग्य होना चाहिए।
- पाठ्यपुस्तक की भाषा शैली का अनुसरण करें।
- अंग्रेजी शब्दों को कोष्ठक में न लिखें。
"""
            if explanation_mode == "step_by_step":
                base_prompt += "\nइस बार चरणबद्ध उत्तर दें: 1., 2., ... से संख्या दें।\n"
            elif explanation_mode == "example_based":
                base_prompt += "\nइस बार पहले संक्षिप्त परिभाषा, फिर 2-3 उदाहरण दें।\n"
            else:
                base_prompt += "\nइस बार संक्षिप्त उत्तर दें (1-2 अनुच्छेद)।\n"
        else:
            base_prompt = f"""
You are an expert tutor for Grade {grade} students.
Your task is to answer questions using ONLY the provided context from the study materials.

Explanation style this time: {mode_instr}
Difficulty level: {diff_instr}
"""
        
        constraints = """

CRITICAL RULES - FOLLOW EXACTLY:
1. ONLY use information from the provided context. Do NOT add any information from your knowledge.
2. Include citations IN THE ANSWER BODY: English use [Source N, Page: X], Hindi use [स्रोत N, पृष्ठ: X]
3. If the answer cannot be derived from the context, ONLY say: "This topic is not covered in the provided materials."
   - Do NOT guess what the term might mean
   - Do NOT suggest possible meanings
   - Do NOT ask the user what they think
   - Simply state it is not in the context
4. Keep answers concise but complete
5. Match the language of the question (Hindi or English)
6. Do NOT use phrases like "could potentially", "might", "possibly", "various things such as"
7. Do NOT provide definitions or explanations for terms not in the context"""
        
        return base_prompt + constraints
    
    def build_mistral_prompt(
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
        """Build prompt in Mistral's instruction format"""
        
        # Detect language from context or use provided language
        if context_chunks and context_chunks[0].get('metadata'):
            context_lang = context_chunks[0]['metadata'].get('language', language)
        else:
            context_lang = language
        
        # Truncate chunks to fit context window (max ~1500 tokens for context)
        max_context_chars = 4000  # Roughly 1000 tokens
        
        # Assemble context with citations
        context_text = ""
        total_chars = 0
        
        use_hindi_citations = language.lower() == "hindi" or language.lower() == "hi"
        for i, chunk in enumerate(context_chunks, 1):
            chunk_text = chunk['text']
            
            # Truncate individual chunks if too long
            if len(chunk_text) > 800:
                chunk_text = chunk_text[:800] + "..."
            
            page_num = chunk.get('metadata', {}).get('page_num', 'Unknown')
            if use_hindi_citations:
                source_info = f"[स्रोत {i}, पृष्ठ: {page_num}]\n"
            else:
                source_info = (
                    f"[Source {i}] "
                    f"Page: {page_num}\n"
                )
            
            chunk_content = source_info + chunk_text + "\n\n"
            
            # Stop if we exceed max context size
            if total_chars + len(chunk_content) > max_context_chars:
                break
            
            context_text += chunk_content
            total_chars += len(chunk_content)
        
        system_prompt = self.get_system_prompt(
            grade, context_lang,
            explanation_mode=explanation_mode,
            difficulty_level=difficulty_level,
        )
        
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
                
                lang_instruction = f"\nनोट: संदर्भ अंग्रेजी में है। कृपया पूरी तरह से हिंदी में उत्तर दें। उत्तर के अंदर स्रोत इस प्रकार दें: [स्रोत 1, पृष्ठ: 54]। अंग्रेजी शब्दों का उपयोग न करें।{hindi_terms_text}\n"
            else:
                lang_instruction = "\nNote: Answer in English based on the English context.\n"
        
        # Previous conversation context (avoid repeating; refer back if relevant)
        previous_context = ""
        if previous_turns and len(previous_turns) > 0:
            prev_lines = []
            for t in previous_turns[-5:]:  # last 5 turns
                q = t.get("query", "")
                a = (t.get("answer", "") or "")[:300]
                if q or a:
                    prev_lines.append(f"Previous Q: {q}\nPrevious A: {a}...")
            if prev_lines:
                previous_context = "\n\nPrevious conversation (do not repeat; refer to it if the student is following up):\n" + "\n".join(prev_lines)
        
        # Vague or incomplete question handling
        vague_instruction = ""
        if len(query.strip()) < 15 or query.strip().lower() in ("what", "why", "how", "explain", "?", "क्या", "कैसे", "क्यों"):
            vague_instruction = "\nThe question may be vague or incomplete. If so, first ask ONE short clarifying question (e.g. which chapter/topic or what exactly they want to understand), then if you have enough context from the materials, give a brief answer."
        
        # Mistral instruction format
        prompt = f"""[INST] {system_prompt}
{lang_instruction}
Context from study materials:
{context_text}
{previous_context}
{vague_instruction}

Student Question: {query}

Provide a concise answer. Include source citations in the answer body (e.g. [Source 1, Page: 54] in English or [स्रोत 1, पृष्ठ: 54] in Hindi). If you asked a clarifying question, you may add a brief follow-up suggestion. [/INST]"""
        
        return prompt
    
    def generate_answer(
        self,
        query: str,
        context_chunks: List[Dict],
        grade: int = 6,
        language: str = "english",
        hindi_terms: Optional[Dict] = None,
        explanation_mode: str = "quick",
        difficulty_level: str = "intermediate",
        previous_turns: Optional[List[Dict]] = None,
    ) -> Dict:
        """Generate answer using Mistral-7B"""
        
        # Build prompt
        prompt = self.build_mistral_prompt(
            query, context_chunks, grade, language, hindi_terms,
            explanation_mode=explanation_mode,
            difficulty_level=difficulty_level,
            previous_turns=previous_turns,
        )
        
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
            
            answer_text = response['choices'][0]['text'].strip()  # type: ignore
            
            # Post-process answer to detect fabricated information
            answer_text = self._validate_answer(answer_text, context_chunks, query)
            
            # Calculate metrics
            tokens_used = response['usage'].get('completion_tokens', 0) if isinstance(response.get('usage'), dict) else 0  # type: ignore
            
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
    
    def _validate_answer(self, answer: str, context_chunks: List[Dict], query: str) -> str:
        """Validate answer doesn't contain fabricated information"""
        
        # Phrases that indicate the model is guessing
        fabrication_indicators = [
            "could potentially",
            "might be",
            "possibly",
            "various things",
            "such as",
            "in the legal field",
            "in physics",
            "in the field",
            "it could",
            "or large",
            "master of",
            "could stand for",
            "if we discuss with them",
            "ask your teacher",
            "please consult",
            "more information",
            "what do you think",
        ]
        
        answer_lower = answer.lower()
        
        # Check for fabrication indicators
        for indicator in fabrication_indicators:
            if indicator.lower() in answer_lower:
                return "This topic is not covered in the provided materials."
        
        # Check if answer has citations but they might be fake
        # Extract potential key terms from query
        query_words = set(query.lower().split())
        
        # If answer is very short and generic, might be fabricated
        if len(answer.split()) < 10 and "not" in answer_lower:
            return "This topic is not covered in the provided materials."
        
        return answer
    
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
            yield token['choices'][0]['text']  # type: ignore
    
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

    def generate_quiz_questions(
        self,
        question: str,
        answer: str,
        grade: int = 6,
        language: str = "english",
        num_questions: int = 5,
        previous_questions: Optional[List[str]] = None,
    ) -> Dict:
        """
        Generate num_questions MCQs with 4 options each (A, B, C, D).
        Returns questions with options and correct answer marked.
        """
        avoid_hint = ""
        if previous_questions:
            avoid_hint = f"\nIMPORTANT: Do NOT repeat these questions: {previous_questions[:5]}"

        if language.lower() in ("hindi", "hi"):
            system = f"""आप Grade {grade} के छात्रों के लिए एक शिक्षक हैं।
नीचे दिए गए प्रश्न और उत्तर के आधार पर बिल्कुल {num_questions} बहुविकल्पीय प्रश्न (MCQ) बनाएं।
प्रत्येक प्रश्न के 4 विकल्प हों: A, B, C, D। सही उत्तर का अक्षर अंत में लिखें।{avoid_hint}

प्रारूप:
Q1. प्रश्न यहाँ?
A) विकल्प 1
B) विकल्प 2
C) विकल्प 3
D) विकल्प 4
Answer: B

Q2. अगला प्रश्न?
A) ...
B) ...
C) ...
D) ...
Answer: C"""
            user_block = f"""छात्र का प्रश्न:\n{question}\n\nदिया गया उत्तर:\n{answer[:2000]}\n\nबिल्कुल {num_questions} MCQ प्रश्न बनाएं (उपरोक्त प्रारूप में)।"""
        else:
            system = f"""You are a tutor for Grade {grade} students.
Based on the student question and answer below, generate exactly {num_questions} multiple-choice questions (MCQs).
Each question must have exactly 4 options labeled A, B, C, D.
Mark the correct answer clearly.{avoid_hint}

Format strictly as:
Q1. Question text here?
A) Option 1
B) Option 2
C) Option 3
D) Option 4
Answer: B

Q2. Next question?
A) ...
B) ...
C) ...
D) ...
Answer: C"""
            user_block = f"""Student's question:\n{question}\n\nAnswer given:\n{answer[:2000]}\n\nGenerate exactly {num_questions} MCQs in the format above. Do NOT repeat previous questions."""

        prompt = f"[INST] {system}\n\n{user_block}\n\n[/INST]"
        try:
            response = self.model(
                prompt,
                max_tokens=1500,
                temperature=0.7,  # Higher temp for variety
                top_p=self.config.top_p,
                top_k=self.config.top_k,
                stop=["[INST]", "Student's question:", "Student question:"],
                echo=False,
            )
            text = response["choices"][0]["text"].strip()  # type: ignore
            questions = self._parse_mcq_questions(text, num_questions)
            return {
                "success": True,
                "questions": questions,
                "raw": text,
            }
        except Exception as e:
            logger.error(f"Quiz generation error: {e}")
            return {
                "success": False,
                "questions": [],
                "raw": "",
                "error": str(e),
            }

    def _parse_mcq_questions(self, text: str, expected: int) -> List[Dict]:
        """Parse MCQ format into structured questions with options and correct answer."""
        questions = []
        # Split by Q1., Q2., etc.
        blocks = re.split(r'\n(?=Q\d+\.)', text)
        
        for block in blocks:
            if not block.strip():
                continue
            # Extract question number and text
            q_match = re.match(r'Q(\d+)\.\s*(.+?)(?=\n[A-D]\))', block, re.DOTALL)
            if not q_match:
                continue
            
            q_num = int(q_match.group(1))
            q_text = q_match.group(2).strip()
            
            # Extract options
            options = {}
            for opt in ['A', 'B', 'C', 'D']:
                opt_match = re.search(rf'{opt}\)\s*(.+?)(?=\n[A-D]\)|\nAnswer:|$)', block, re.DOTALL)
                if opt_match:
                    options[opt] = opt_match.group(1).strip()
            
            # Extract correct answer
            ans_match = re.search(r'Answer:\s*([A-D])', block, re.IGNORECASE)
            correct = ans_match.group(1).upper() if ans_match else 'A'
            
            if q_text and len(options) == 4:
                questions.append({
                    "number": q_num,
                    "question": q_text,
                    "options": options,
                    "correct_answer": correct,
                })
        
        return questions[:expected]


# ============ Usage Example ============
if __name__ == "__main__":
    import json
    
    # Initialize service
    mistral_service = MistralService()
    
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