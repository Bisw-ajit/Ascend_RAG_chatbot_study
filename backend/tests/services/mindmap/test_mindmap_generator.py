"""
Unit tests for Mindmap Generator (services/mindmap/mindmap_generator.py)
Tests: generation, parsing, fallback, edge cases.
"""
import pytest
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

# Add backend root to path
backend_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(backend_root))


class TestMindmapGenerator:
    """Test MindmapGenerator class"""

    def test_init_without_llm(self):
        """Test initialization without LLM"""
        from services.mindmap.mindmap_generator import MindmapGenerator
        
        generator = MindmapGenerator(llm_service=None)
        
        assert generator.llm_service is None

    def test_init_with_llm(self):
        """Test initialization with LLM"""
        from services.mindmap.mindmap_generator import MindmapGenerator
        
        mock_llm = MagicMock()
        generator = MindmapGenerator(llm_service=mock_llm)
        
        assert generator.llm_service is mock_llm

    def test_generate_mindmap_without_llm(self):
        """Test fallback generation without LLM"""
        from services.mindmap.mindmap_generator import MindmapGenerator
        
        generator = MindmapGenerator(llm_service=None)
        
        result = generator.generate_mindmap(
            topic="Photosynthesis",
            context="Some context about photosynthesis",
            grade=6,
            language="english"
        )
        
        assert 'central_node' in result
        assert result['central_node']['label'] == "Photosynthesis"
        assert 'branches' in result
        assert result['central_node']['is_central'] == True
        assert result.get('metadata', {}).get('fallback') == True

    def test_generate_mindmap_with_llm_success(self):
        """Test generation with LLM"""
        from services.mindmap.mindmap_generator import MindmapGenerator
        
        mock_llm = MagicMock()
        mock_response = {
            "choices": [{
                "text": """CENTRAL: Photosynthesis
BRANCH: Process
  SUB: Sunlight
  SUB: CO2
BRANCH: Importance
  SUB: Food
  SUB: Oxygen"""
            }]
        }
        mock_llm.model.return_value = mock_response
        
        generator = MindmapGenerator(llm_service=mock_llm)
        
        result = generator.generate_mindmap(
            topic="Photosynthesis",
            context="Some context",
            grade=6,
            language="english"
        )
        
        assert 'central_node' in result
        assert 'branches' in result
        assert len(result['branches']) >= 1

    def test_generate_mindmap_with_llm_error(self):
        """Test fallback when LLM fails"""
        from services.mindmap.mindmap_generator import MindmapGenerator
        
        mock_llm = MagicMock()
        mock_llm.model.side_effect = Exception("LLM Error")
        
        generator = MindmapGenerator(llm_service=mock_llm)
        
        result = generator.generate_mindmap(
            topic="Test Topic",
            grade=6
        )
        
        assert 'central_node' in result
        assert result['central_node']['label'] == "Test Topic"


class TestMindmapParsing:
    """Test mindmap parsing"""

    def test_parse_mindmap_response(self):
        """Test parsing LLM response"""
        from services.mindmap.mindmap_generator import MindmapGenerator
        
        generator = MindmapGenerator(llm_service=None)
        
        raw_text = """CENTRAL: Photosynthesis
BRANCH: Process
  SUB: Sunlight
  SUB: Water
  SUB: CO2
BRANCH: Products
  SUB: Glucose
  SUB: Oxygen"""
        
        result = generator._parse_mindmap_response(
            raw_text,
            "Photosynthesis",
            max_branches=6,
            max_subbranches=4
        )
        
        assert result['central_node']['label'] == "Photosynthesis"
        assert len(result['branches']) >= 1
        assert result['branches'][0]['label'] == "Process"
        assert len(result['branches'][0]['sub_branches']) >= 1

    def test_parse_mindmap_with_colors(self):
        """Test that branches have colors"""
        from services.mindmap.mindmap_generator import MindmapGenerator
        
        generator = MindmapGenerator(llm_service=None)
        
        raw_text = """CENTRAL: Topic
BRANCH: Branch1
  SUB: Sub1
BRANCH: Branch2
  SUB: Sub2"""
        
        result = generator._parse_mindmap_response(raw_text, "Topic", 6, 4)
        
        assert 'color' in result['branches'][0]
        assert result['branches'][0]['color'].startswith('#')

    def test_parse_mindmap_invalid_response(self):
        """Test fallback for invalid response"""
        from services.mindmap.mindmap_generator import MindmapGenerator
        
        generator = MindmapGenerator(llm_service=None)
        
        result = generator._parse_mindmap_response(
            "Invalid response",
            "Topic",
            max_branches=6,
            max_subbranches=4
        )
        
        assert 'central_node' in result


class TestMindmapFallback:
    """Test fallback generation"""

    def test_fallback_generation(self):
        """Test fallback mindmap generation"""
        from services.mindmap.mindmap_generator import MindmapGenerator
        
        generator = MindmapGenerator(llm_service=None)
        
        result = generator._generate_fallback_mindmap(
            topic="Test Topic",
            context="Some context with Important Terms"
        )
        
        assert result['central_node']['label'] == "Test Topic"
        assert 'branches' in result
        assert result['metadata']['fallback'] == True

    def test_fallback_with_no_context(self):
        """Test fallback with no context"""
        from services.mindmap.mindmap_generator import MindmapGenerator
        
        generator = MindmapGenerator(llm_service=None)
        
        result = generator._generate_fallback_mindmap(
            topic="Test Topic",
            context=None
        )
        
        assert result['central_node']['label'] == "Test Topic"
        assert len(result['branches']) >= 1


class TestMindmapPromptBuilding:
    """Test prompt building"""

    def test_build_prompt_english(self):
        """Test English prompt building"""
        from services.mindmap.mindmap_generator import MindmapGenerator
        
        generator = MindmapGenerator(llm_service=None)
        
        prompt = generator._build_mindmap_prompt(
            topic="Photosynthesis",
            context="Some context",
            grade=6,
            language="english",
            max_branches=6,
            max_subbranches=4
        )
        
        assert "[INST]" in prompt
        assert "Photosynthesis" in prompt

    def test_build_prompt_hindi(self):
        """Test Hindi prompt building"""
        from services.mindmap.mindmap_generator import MindmapGenerator
        
        generator = MindmapGenerator(llm_service=None)
        
        prompt = generator._build_mindmap_prompt(
            topic="प्रकाश संश्लेषण",
            context=None,
            grade=6,
            language="hindi",
            max_branches=6,
            max_subbranches=4
        )
        
        assert "[INST]" in prompt
        assert "hindi" in prompt.lower() or "हिंदी" in prompt

    def test_build_prompt_with_context(self):
        """Test prompt includes context"""
        from services.mindmap.mindmap_generator import MindmapGenerator
        
        generator = MindmapGenerator(llm_service=None)
        
        prompt = generator._build_mindmap_prompt(
            topic="Topic",
            context="This is the context",
            grade=6,
            language="english",
            max_branches=6,
            max_subbranches=4
        )
        
        assert "This is the context" in prompt


class TestMindmapEdgeCases:
    """Edge case tests"""

    def test_generate_with_max_branches_limit(self):
        """Test branch limiting"""
        from services.mindmap.mindmap_generator import MindmapGenerator
        
        generator = MindmapGenerator(llm_service=None)
        
        result = generator.generate_mindmap(
            topic="Topic",
            grade=6,
            max_branches=3,
            max_subbranches=2
        )
        
        assert len(result['branches']) <= 3

    def test_generate_with_max_subbranches_limit(self):
        """Test sub-branch limiting"""
        from services.mindmap.mindmap_generator import MindmapGenerator
        
        generator = MindmapGenerator(llm_service=None)
        
        raw_text = """CENTRAL: Topic
BRANCH: B1
  SUB: S1
  SUB: S2
  SUB: S3
  SUB: S4
BRANCH: B2
  SUB: S1"""
        
        result = generator._parse_mindmap_response(
            raw_text,
            "Topic",
            max_branches=6,
            max_subbranches=2
        )
        
        assert len(result['branches'][0]['sub_branches']) <= 2


class TestMindmapConvenienceFunction:
    """Test convenience function"""

    def test_generate_mindmap_from_content(self):
        """Test convenience function"""
        from services.mindmap.mindmap_generator import generate_mindmap_from_content
        
        result = generate_mindmap_from_content(
            topic="Photosynthesis",
            context="Some context",
            llm_service=None,
            grade=6,
            language="english"
        )
        
        assert 'central_node' in result
        assert result['central_node']['label'] == "Photosynthesis"
