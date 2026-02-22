"""
Mindmap Generator Service for Visual Learning.

Generates hierarchical mindmap data (JSON) from a question/answer/topic.
The frontend will render this as an interactive mindmap visualization.
Similar to Google NotebookLM's mindmap feature.
"""

import re
import logging
from typing import Dict, List, Optional, Any

logger = logging.getLogger(__name__)


class MindmapGenerator:
    """Generate mindmap JSON structure from content using LLM."""
    
    def __init__(self, llm_service=None):
        """
        Initialize mindmap generator.
        
        Args:
            llm_service: MistralService instance for generating mindmap content
        """
        self.llm_service = llm_service
    
    def generate_mindmap(
        self,
        topic: str,
        context: Optional[str] = None,
        grade: int = 6,
        language: str = "english",
        max_branches: int = 6,
        max_subbranches: int = 4,
    ) -> Dict[str, Any]:
        """
        Generate a mindmap structure from a topic/question.
        
        Args:
            topic: The main topic or question to create mindmap for
            context: Optional context/answer text to base the mindmap on
            grade: Student grade level for complexity adjustment
            language: Output language (english/hindi)
            max_branches: Maximum main branches from central node
            max_subbranches: Maximum sub-branches per branch
        
        Returns:
            Dict with mindmap structure ready for frontend rendering:
            {
                "central_node": {"id": "root", "label": "Topic", "is_central": true},
                "branches": [
                    {
                        "id": "branch_1",
                        "label": "Key Concept 1",
                        "color": "#color",
                        "sub_branches": [
                            {"id": "sub_1_1", "label": "Detail 1"},
                            ...
                        ]
                    },
                    ...
                ]
            }
        """
        if not self.llm_service:
            return self._generate_fallback_mindmap(topic, context)
        
        # Generate mindmap content using LLM
        prompt = self._build_mindmap_prompt(
            topic=topic,
            context=context,
            grade=grade,
            language=language,
            max_branches=max_branches,
            max_subbranches=max_subbranches,
        )
        
        try:
            response = self.llm_service.model(
                prompt,
                max_tokens=800,
                temperature=0.5,
                top_p=0.9,
                stop=["[INST]"],
                echo=False,
            )
            raw_text = response["choices"][0]["text"].strip()
            return self._parse_mindmap_response(raw_text, topic, max_branches, max_subbranches)
        except Exception as e:
            logger.error(f"Mindmap generation error: {e}")
            return self._generate_fallback_mindmap(topic, context)
    
    def _build_mindmap_prompt(
        self,
        topic: str,
        context: Optional[str],
        grade: int,
        language: str,
        max_branches: int,
        max_subbranches: int,
    ) -> str:
        """Build the prompt for LLM to generate mindmap structure."""
        
        context_section = ""
        if context:
            context_section = f"\n\nReference content:\n{context[:1500]}"
        
        if language.lower() in ("hindi", "hi"):
            system = f"""आप एक शिक्षा मित्र हैं जो विषयों को विज़ुअल माइंडमैप में बदलते हैं।
Topic: "{topic}"{context_section}

इस विषय के लिए एक माइंडमैप बनाएं। प्रारूप:
- Central: मुख्य विषय
- Branches: बिल्कुल {max_branches} मुख्य शाखाएं (key concepts)
- Sub-branches: प्रत्येक शाखा के {max_subbranches} sub-topics

OUTPUT FORMAT (strictly follow):
CENTRAL: [मुख्य विषय]
BRANCH: [शाखा 1 नाम]
  SUB: [उप-शाखा 1]
  SUB: [उप-शाखा 2]
  SUB: [उप-शाखा 3]
BRANCH: [शाखा 2 नाम]
  SUB: [उप-शाखा 1]
  SUB: [उप-शाखा 2]
...

केवल ऊपर दिए गए प्रारूप में आउटपुट दें।"""
        else:
            system = f"""You are an educational mindmap creator. Create a visual mindmap structure for students.

Topic: "{topic}"{context_section}

Create a mindmap with:
- Central node: The main topic
- Branches: Exactly {max_branches} main branches (key concepts)
- Sub-branches: Up to {max_subbranches} details per branch

OUTPUT FORMAT (strictly follow this):
CENTRAL: [Main Topic]
BRANCH: [Branch 1 Name]
  SUB: [Sub-topic 1]
  SUB: [Sub-topic 2]
  SUB: [Sub-topic 3]
BRANCH: [Branch 2 Name]
  SUB: [Sub-topic 1]
  SUB: [Sub-topic 2]
...

Keep labels short (2-6 words). Grade level: {grade}. Output ONLY the mindmap structure above."""
        
        return f"[INST] {system} [/INST]"
    
    def _parse_mindmap_response(
        self,
        raw_text: str,
        topic: str,
        max_branches: int,
        max_subbranches: int,
    ) -> Dict[str, Any]:
        """Parse LLM response into structured mindmap JSON."""
        
        # Colors for branches (frontend can override)
        branch_colors = [
            "#FF6B6B",  # Red
            "#4ECDC4",  # Teal
            "#45B7D1",  # Blue
            "#96CEB4",  # Green
            "#FFEAA7",  # Yellow
            "#DDA0DD",  # Plum
            "#98D8C8",  # Mint
            "#F7DC6F",  # Gold
        ]
        
        branches = []
        current_branch = None
        branch_count = 0
        
        lines = raw_text.split("\n")
        
        # Extract central node
        central_label = topic
        for line in lines:
            if line.strip().upper().startswith("CENTRAL:"):
                central_label = line.split(":", 1)[1].strip()
                break
        
        # Parse branches and sub-branches
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Match BRANCH: pattern
            branch_match = re.match(r'^BRANCH:\s*(.+)$', line, re.IGNORECASE)
            if branch_match and branch_count < max_branches:
                # Save previous branch
                if current_branch:
                    branches.append(current_branch)
                
                branch_count += 1
                current_branch = {
                    "id": f"branch_{branch_count}",
                    "label": branch_match.group(1).strip(),
                    "color": branch_colors[(branch_count - 1) % len(branch_colors)],
                    "sub_branches": [],
                }
                continue
            
            # Match SUB: pattern
            sub_match = re.match(r'^SUB:\s*(.+)$', line, re.IGNORECASE)
            if sub_match and current_branch and len(current_branch["sub_branches"]) < max_subbranches:
                sub_count = len(current_branch["sub_branches"]) + 1
                current_branch["sub_branches"].append({
                    "id": f"sub_{branch_count}_{sub_count}",
                    "label": sub_match.group(1).strip(),
                })
        
        # Don't forget the last branch
        if current_branch:
            branches.append(current_branch)
        
        # If parsing failed, use fallback
        if not branches:
            return self._generate_fallback_mindmap(topic, None)
        
        return {
            "central_node": {
                "id": "root",
                "label": central_label,
                "is_central": True,
            },
            "branches": branches[:max_branches],
            "metadata": {
                "topic": topic,
                "total_branches": len(branches[:max_branches]),
                "language": "english",
            },
        }
    
    def _generate_fallback_mindmap(
        self,
        topic: str,
        context: Optional[str],
    ) -> Dict[str, Any]:
        """Generate a simple fallback mindmap when LLM is unavailable."""
        
        # Extract key terms from context if available
        key_terms = []
        if context:
            # Simple extraction of capitalized or important terms
            words = re.findall(r'\b[A-Z][a-z]{3,}\b', context[:500])
            key_terms = list(set(words))[:6]
        
        # Default structure
        if not key_terms:
            key_terms = ["Definition", "Process", "Importance", "Examples", "Key Terms", "Related Topics"]
        
        branch_colors = ["#FF6B6B", "#4ECDC4", "#45B7D1", "#96CEB4", "#FFEAA7", "#DDA0DD"]
        
        branches = []
        for i, term in enumerate(key_terms[:6]):
            branches.append({
                "id": f"branch_{i+1}",
                "label": term,
                "color": branch_colors[i % len(branch_colors)],
                "sub_branches": [
                    {"id": f"sub_{i+1}_1", "label": "Detail 1"},
                    {"id": f"sub_{i+1}_2", "label": "Detail 2"},
                ],
            })
        
        return {
            "central_node": {
                "id": "root",
                "label": topic,
                "is_central": True,
            },
            "branches": branches,
            "metadata": {
                "topic": topic,
                "total_branches": len(branches),
                "fallback": True,
            },
        }


# Convenience function for direct use
def generate_mindmap_from_content(
    topic: str,
    context: Optional[str] = None,
    llm_service=None,
    grade: int = 6,
    language: str = "english",
) -> Dict[str, Any]:
    """
    Generate mindmap JSON from topic and optional context.
    Ready for frontend rendering with libraries like:
    - react-mindmap
    - d3.js
    - mermaid.js
    - vis.js
    """
    generator = MindmapGenerator(llm_service=llm_service)
    return generator.generate_mindmap(
        topic=topic,
        context=context,
        grade=grade,
        language=language,
    )


# ============ Usage Example ============
if __name__ == "__main__":
    import json
    
    # Example without LLM (fallback mode)
    topic = "Photosynthesis"
    context = """
    Photosynthesis is the process by which green plants make their food using 
    sunlight, carbon dioxide, and water. It occurs in the leaves of plants, 
    specifically in chloroplasts containing chlorophyll. The process produces 
    glucose and oxygen. It is essential for life on Earth as it provides food 
    and oxygen for all living organisms.
    """
    
    result = generate_mindmap_from_content(topic=topic, context=context)
    print(json.dumps(result, indent=2))
