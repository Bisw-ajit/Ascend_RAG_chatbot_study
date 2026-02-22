"""
Unit tests for Document Processor (services/ingestion/document_processor.py)
Tests: PDF extraction, TXT extraction, text cleaning, chunking, file processing.
"""
import pytest
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch, mock_open
import io

# Add backend root to path
backend_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(backend_root))


class TestTextCleaning:
    """Test text cleaning functions"""

    def test_clean_text_normalizes_whitespace(self):
        """Test whitespace normalization"""
        from services.ingestion.document_processor import _clean_text
        
        text = "This    has   many     spaces"
        result = _clean_text(text)
        
        assert "    " not in result
        assert result == "This has many spaces"

    def test_clean_text_removes_control_chars(self):
        """Test control character removal"""
        from services.ingestion.document_processor import _clean_text
        
        text = "Hello\x00\x01World"
        result = _clean_text(text)
        
        assert "\x00" not in result
        assert "\x01" not in result

    def test_clean_text_strips(self):
        """Test text stripping"""
        from services.ingestion.document_processor import _clean_text
        
        text = "   Hello World   "
        result = _clean_text(text)
        
        assert result == "Hello World"


class TestPDFExtraction:
    """Test PDF text extraction"""

    @patch('services.ingestion.document_processor.PdfReader')
    def test_extract_text_from_pdf(self, mock_pdf_reader):
        """Test basic PDF extraction"""
        mock_page1 = MagicMock()
        mock_page1.extract_text.return_value = "Page 1 content"
        
        mock_page2 = MagicMock()
        mock_page2.extract_text.return_value = "Page 2 content"
        
        mock_reader = MagicMock()
        mock_reader.pages = [mock_page1, mock_page2]
        mock_pdf_reader.return_value = mock_reader
        
        from services.ingestion.document_processor import extract_text_from_pdf
        
        result = extract_text_from_pdf(file_content=b"fake pdf content")
        
        assert len(result) == 2
        assert result[0]['page_num'] == 1
        assert result[0]['text'] == "Page 1 content"
        assert result[1]['page_num'] == 2
        assert result[1]['text'] == "Page 2 content"

    @patch('services.ingestion.document_processor.PdfReader')
    def test_extract_text_from_pdf_empty_pages(self, mock_pdf_reader):
        """Test PDF with empty pages"""
        mock_page = MagicMock()
        mock_page.extract_text.return_value = "   "
        
        mock_reader = MagicMock()
        mock_reader.pages = [mock_page]
        mock_pdf_reader.return_value = mock_reader
        
        from services.ingestion.document_processor import extract_text_from_pdf
        
        result = extract_text_from_pdf(file_content=b"fake pdf")
        
        assert len(result) == 0

    def test_extract_text_from_pdf_requires_input(self):
        """Test PDF extraction requires input"""
        from services.ingestion.document_processor import extract_text_from_pdf
        
        result = extract_text_from_pdf()
        
        assert result == []


class TestTXTExtraction:
    """Test TXT text extraction"""

    def test_extract_text_from_txt_utf8(self):
        """Test TXT extraction with UTF-8"""
        from services.ingestion.document_processor import extract_text_from_txt
        
        content = "Hello World".encode('utf-8')
        
        result = extract_text_from_txt(content, "test.txt")
        
        assert len(result) == 1
        assert result[0]['page_num'] == 1
        assert "Hello World" in result[0]['text']

    def test_extract_text_from_txt_latin1(self):
        """Test TXT extraction with Latin-1 fallback"""
        from services.ingestion.document_processor import extract_text_from_txt
        
        content = "Hello".encode('latin-1')
        
        result = extract_text_from_txt(content, "test.txt")
        
        assert len(result) == 1

    def test_extract_text_from_txt_empty(self):
        """Test empty TXT"""
        from services.ingestion.document_processor import extract_text_from_txt
        
        result = extract_text_from_txt(b"   ", "test.txt")
        
        assert len(result) == 0


class TestChunking:
    """Test text chunking"""

    def test_chunk_text_basic(self):
        """Test basic chunking"""
        from services.ingestion.document_processor import chunk_text
        
        pages = [{"page_num": 1, "text": "A" * 3000}]
        
        result = chunk_text(pages, chunk_size=1000, overlap=100)
        
        assert len(result) >= 2
        assert result[0]['page_num'] == 1

    def test_chunk_text_with_overlap(self):
        """Test chunking with overlap"""
        from services.ingestion.document_processor import chunk_text
        
        pages = [{"page_num": 1, "text": "ABCDEFGHIJ"}]
        
        result = chunk_text(pages, chunk_size=5, overlap=2)
        
        assert len(result) >= 1

    def test_chunk_text_empty_pages(self):
        """Test chunking empty pages"""
        from services.ingestion.document_processor import chunk_text
        
        result = chunk_text([])
        
        assert result == []

    def test_chunk_text_multiple_pages(self):
        """Test chunking multiple pages"""
        from services.ingestion.document_processor import chunk_text
        
        pages = [
            {"page_num": 1, "text": "Page 1 content here"},
            {"page_num": 2, "text": "Page 2 content here"}
        ]
        
        result = chunk_text(pages)
        
        assert result[0]['page_num'] == 1
        assert result[-1]['page_num'] == 2


class TestFileProcessing:
    """Test file processing"""

    def test_process_uploaded_file_pdf(self):
        """Test processing PDF file"""
        with patch('services.ingestion.document_processor.extract_text_from_pdf') as mock_extract:
            mock_extract.return_value = [
                {"page_num": 1, "text": "Sample text content for testing"}
            ]
            
            from services.ingestion.document_processor import process_uploaded_file
            
            result = process_uploaded_file(
                file_content=b"fake pdf",
                filename="test.pdf",
                grade=6,
                subject="science",
                language="english"
            )
            
            assert len(result) >= 1
            assert result[0]['grade'] == 6
            assert result[0]['subject'] == 'science'

    def test_process_uploaded_file_txt(self):
        """Test processing TXT file"""
        from services.ingestion.document_processor import process_uploaded_file
        
        result = process_uploaded_file(
            file_content=b"Sample text content",
            filename="test.txt",
            grade=6,
            subject="science",
            language="english"
        )
        
        assert len(result) >= 1
        assert result[0]['grade'] == 6

    def test_process_uploaded_file_unsupported(self):
        """Test unsupported file type"""
        from services.ingestion.document_processor import process_uploaded_file
        
        with pytest.raises(ValueError) as exc_info:
            process_uploaded_file(
                file_content=b"data",
                filename="test.docx"
            )
        
        assert "Unsupported" in str(exc_info.value)

    def test_process_uploaded_file_empty_content(self):
        """Test processing empty file"""
        from services.ingestion.document_processor import process_uploaded_file
        
        result = process_uploaded_file(
            file_content=b"",
            filename="empty.txt"
        )
        
        assert result == []

    def test_process_uploaded_file_metadata(self):
        """Test that metadata is correctly added"""
        from services.ingestion.document_processor import process_uploaded_file
        
        result = process_uploaded_file(
            file_content=b"Sample text",
            filename="test.pdf",
            grade=7,
            subject="mathematics",
            language="english",
            session_id="session-123",
            material_type="textbook"
        )
        
        if result:
            assert result[0]['grade'] == 7
            assert result[0]['subject'] == 'mathematics'
            assert result[0]['language'] == 'english'
            assert result[0]['source_type'] == 'uploaded'

    def test_process_uploaded_file_chunk_id_uniqueness(self):
        """Test chunk IDs are unique"""
        from services.ingestion.document_processor import process_uploaded_file
        
        result = process_uploaded_file(
            file_content=b"A" * 10000,
            filename="long.pdf",
            grade=6,
            subject="science"
        )
        
        chunk_ids = [c['chunk_id'] for c in result]
        assert len(chunk_ids) == len(set(chunk_ids))

    def test_process_uploaded_file_by_filename_extension(self):
        """Test processing by filename when no content"""
        from services.ingestion.document_processor import process_uploaded_file
        
        result = process_uploaded_file(
            filename="test.txt",
            grade=6,
            subject="science"
        )
        
        assert isinstance(result, list)
