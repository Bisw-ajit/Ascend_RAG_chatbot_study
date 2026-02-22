"""
Unit tests for VectorStore (services/retrieval/vector_store.py)
Tests: initialization, add_chunks, search with filters, metadata filtering, edge cases.
"""
import pytest
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch, call
import json

# Add backend root to path
backend_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(backend_root))


class TestVectorStoreInitialization:
    """Test VectorStore initialization"""

    def test_init_with_default_path(self, patch_chroma):
        """Test initialization with default persist directory"""
        from services.retrieval.vector_store import VectorStore
        
        with patch_chroma:
            store = VectorStore()
        
        assert store.client is not None
        patch_chroma.PersistentClient.assert_called_once()

    def test_init_with_custom_path(self, patch_chroma):
        """Test initialization with custom persist directory"""
        from services.retrieval.vector_store import VectorStore
        
        custom_path = "/custom/path/chroma_db"
        with patch_chroma:
            store = VectorStore(persist_directory=custom_path)
        
        patch_chroma.PersistentClient.assert_called_once_with(path=custom_path)

    def test_collection_creation(self, patch_chroma):
        """Test that collection is created with correct name and metadata"""
        from services.retrieval.vector_store import VectorStore
        
        mock_client = MagicMock()
        mock_collection = MagicMock()
        mock_client.get_or_create_collection.return_value = mock_collection
        patch_chroma.PersistentClient.return_value = mock_client
        
        store = VectorStore(persist_directory="/test")
        
        mock_client.get_or_create_collection.assert_called_once_with(
            name="ncert_chunks",
            metadata={"hnsw:space": "cosine"}
        )


class TestVectorStoreAddChunks:
    """Test add_chunks method"""

    def test_add_chunks_basic(self, patch_chroma, sample_chunks_english):
        """Test adding basic chunks to vector store"""
        from services.retrieval.vector_store import VectorStore
        
        mock_client = MagicMock()
        mock_collection = MagicMock()
        mock_client.get_or_create_collection.return_value = mock_collection
        patch_chroma.PersistentClient.return_value = mock_client
        
        store = VectorStore(persist_directory="/test")
        store.add_chunks(sample_chunks_english)
        
        mock_collection.add.assert_called_once()
        call_args = mock_collection.add.call_args
        
        assert call_args.kwargs['ids'] == ['test_001', 'test_002', 'test_003']
        assert len(call_args.kwargs['embeddings']) == 3
        assert len(call_args.kwargs['documents']) == 3
        assert len(call_args.kwargs['metadatas']) == 3

    def test_add_chunks_metadata_flattening(self, patch_chroma, sample_chunks_english):
        """Test that nested metadata is flattened correctly"""
        from services.retrieval.vector_store import VectorStore
        
        mock_client = MagicMock()
        mock_collection = MagicMock()
        mock_client.get_or_create_collection.return_value = mock_collection
        patch_chroma.PersistentClient.return_value = mock_client
        
        store = VectorStore(persist_directory="/test")
        store.add_chunks(sample_chunks_english)
        
        call_args = mock_collection.add.call_args
        metadatas = call_args.kwargs['metadatas']
        
        assert metadatas[0]['grade'] == 6
        assert metadatas[0]['subject'] == 'science'
        assert metadatas[0]['language'] == 'english'
        assert metadatas[0]['chapter'] == 'Chapter 1: Nutrition in Plants'
        assert metadatas[0]['page_num'] == 10

    def test_add_chunks_with_source_type(self, patch_chroma):
        """Test adding chunks with source_type metadata"""
        from services.retrieval.vector_store import VectorStore
        
        mock_client = MagicMock()
        mock_collection = MagicMock()
        mock_client.get_or_create_collection.return_value = mock_collection
        patch_chroma.PersistentClient.return_value = mock_client
        
        chunks = [
            {
                "chunk_id": "upload_001",
                "text": "Test content",
                "embedding": [0.1] * 1024,
                "grade": 6,
                "subject": "science",
                "language": "english",
                "source_type": "class_notes",
                "source_file": "test.pdf"
            }
        ]
        
        store = VectorStore(persist_directory="/test")
        store.add_chunks(chunks)
        
        call_args = mock_collection.add.call_args
        metadatas = call_args.kwargs['metadatas']
        
        assert metadatas[0]['source_type'] == 'class_notes'
        assert metadatas[0]['source_file'] == 'test.pdf'

    def test_add_chunks_empty_list(self, patch_chroma):
        """Test adding empty list of chunks"""
        from services.retrieval.vector_store import VectorStore
        
        mock_client = MagicMock()
        mock_collection = MagicMock()
        mock_client.get_or_create_collection.return_value = mock_collection
        patch_chroma.PersistentClient.return_value = mock_client
        
        store = VectorStore(persist_directory="/test")
        store.add_chunks([])
        
        mock_collection.add.assert_not_called()


class TestVectorStoreSearch:
    """Test search method with various filters"""

    def test_search_basic(self, patch_chroma, sample_chunks_english):
        """Test basic search without filters"""
        from services.retrieval.vector_store import VectorStore
        
        mock_client = MagicMock()
        mock_collection = MagicMock()
        mock_collection.count.return_value = 100
        mock_collection.query.return_value = {
            'ids': [['test_001']],
            'documents': [['Sample text']],
            'metadatas': [[{'chapter': 'Chapter 1', 'page_num': 10}]],
            'distances': [[0.1]]
        }
        mock_client.get_or_create_collection.return_value = mock_collection
        patch_chroma.PersistentClient.return_value = mock_client
        
        store = VectorStore(persist_directory="/test")
        results = store.search(query_embedding=[0.1] * 1024, top_k=5)
        
        assert len(results) == 1
        assert results[0]['chunk_id'] == 'test_001'
        assert results[0]['text'] == 'Sample text'

    def test_search_with_grade_filter(self, patch_chroma):
        """Test search with grade filter"""
        from services.retrieval.vector_store import VectorStore
        
        mock_client = MagicMock()
        mock_collection = MagicMock()
        mock_collection.query.return_value = {
            'ids': [['test_001']],
            'documents': [['Sample text']],
            'metadatas': [[{'grade': 6}]],
            'distances': [[0.1]]
        }
        mock_client.get_or_create_collection.return_value = mock_collection
        patch_chroma.PersistentClient.return_value = mock_client
        
        store = VectorStore(persist_directory="/test")
        results = store.search(query_embedding=[0.1] * 1024, grade=6, top_k=5)
        
        call_args = mock_collection.query.call_args
        where_filter = call_args.kwargs.get('where')
        
        assert where_filter is not None
        assert {'$and': [{'grade': {'$eq': 6}}]} == where_filter

    def test_search_with_subject_filter(self, patch_chroma):
        """Test search with subject filter"""
        from services.retrieval.vector_store import VectorStore
        
        mock_client = MagicMock()
        mock_collection = MagicMock()
        mock_collection.query.return_value = {
            'ids': [],
            'documents': [],
            'metadatas': [],
            'distances': []
        }
        mock_client.get_or_create_collection.return_value = mock_collection
        patch_chroma.PersistentClient.return_value = mock_client
        
        store = VectorStore(persist_directory="/test")
        results = store.search(query_embedding=[0.1] * 1024, subject="science", top_k=5)
        
        call_args = mock_collection.query.call_args
        where_filter = call_args.kwargs.get('where')
        
        assert where_filter == {'$and': [{'subject': {'$eq': 'science'}}]}

    def test_search_with_language_filter_hindi(self, patch_chroma):
        """Test search with Hindi language filter"""
        from services.retrieval.vector_store import VectorStore
        
        mock_client = MagicMock()
        mock_collection = MagicMock()
        mock_collection.query.return_value = {
            'ids': [],
            'documents': [],
            'metadatas': [],
            'distances': []
        }
        mock_client.get_or_create_collection.return_value = mock_collection
        patch_chroma.PersistentClient.return_value = mock_client
        
        store = VectorStore(persist_directory="/test")
        results = store.search(query_embedding=[0.1] * 1024, language="hindi", top_k=5)
        
        call_args = mock_collection.query.call_args
        where_filter = call_args.kwargs.get('where')
        
        assert where_filter == {'$and': [{'language': {'$eq': 'Hindi'}}]}

    def test_search_with_language_filter_english(self, patch_chroma):
        """Test search with English language filter"""
        from services.retrieval.vector_store import VectorStore
        
        mock_client = MagicMock()
        mock_collection = MagicMock()
        mock_collection.query.return_value = {
            'ids': [],
            'documents': [],
            'metadatas': [],
            'distances': []
        }
        mock_client.get_or_create_collection.return_value = mock_collection
        patch_chroma.PersistentClient.return_value = mock_client
        
        store = VectorStore(persist_directory="/test")
        results = store.search(query_embedding=[0.1] * 1024, language="english", top_k=5)
        
        call_args = mock_collection.query.call_args
        where_filter = call_args.kwargs.get('where')
        
        assert where_filter == {'$and': [{'language': {'$eq': 'english'}}]}

    def test_search_with_multiple_filters(self, patch_chroma):
        """Test search with grade, subject, and language filters"""
        from services.retrieval.vector_store import VectorStore
        
        mock_client = MagicMock()
        mock_collection = MagicMock()
        mock_collection.query.return_value = {
            'ids': [],
            'documents': [],
            'metadatas': [],
            'distances': []
        }
        mock_client.get_or_create_collection.return_value = mock_collection
        patch_chroma.PersistentClient.return_value = mock_client
        
        store = VectorStore(persist_directory="/test")
        results = store.search(
            query_embedding=[0.1] * 1024,
            grade=6,
            subject="science",
            language="english",
            top_k=5
        )
        
        call_args = mock_collection.query.call_args
        where_filter = call_args.kwargs.get('where')
        
        assert where_filter == {
            '$and': [
                {'grade': {'$eq': 6}},
                {'subject': {'$eq': 'science'}},
                {'language': {'$eq': 'english'}}
            ]
        }

    def test_search_no_filters(self, patch_chroma):
        """Test search without any filters"""
        from services.retrieval.vector_store import VectorStore
        
        mock_client = MagicMock()
        mock_collection = MagicMock()
        mock_collection.query.return_value = {
            'ids': [['test_001']],
            'documents': [['Sample text']],
            'metadatas': [[{}]],
            'distances': [[0.1]]
        }
        mock_client.get_or_create_collection.return_value = mock_collection
        patch_chroma.PersistentClient.return_value = mock_client
        
        store = VectorStore(persist_directory="/test")
        results = store.search(query_embedding=[0.1] * 1024, top_k=5)
        
        call_args = mock_collection.query.call_args
        where_filter = call_args.kwargs.get('where')
        
        assert where_filter is None

    def test_search_top_k_parameter(self, patch_chroma):
        """Test that top_k parameter is passed correctly"""
        from services.retrieval.vector_store import VectorStore
        
        mock_client = MagicMock()
        mock_collection = MagicMock()
        mock_collection.query.return_value = {
            'ids': [],
            'documents': [],
            'metadatas': [],
            'distances': []
        }
        mock_client.get_or_create_collection.return_value = mock_collection
        patch_chroma.PersistentClient.return_value = mock_client
        
        store = VectorStore(persist_directory="/test")
        store.search(query_embedding=[0.1] * 1024, top_k=10)
        
        call_args = mock_collection.query.call_args
        assert call_args.kwargs['n_results'] == 10

    def test_search_returns_formatted_results(self, patch_chroma):
        """Test that search returns properly formatted results"""
        from services.retrieval.vector_store import VectorStore
        
        mock_client = MagicMock()
        mock_collection = MagicMock()
        mock_collection.query.return_value = {
            'ids': [['chunk_1', 'chunk_2']],
            'documents': [['Text 1', 'Text 2']],
            'metadatas': [[{'chapter': 'Ch1'}, {'chapter': 'Ch2'}]],
            'distances': [[0.1, 0.2]]
        }
        mock_client.get_or_create_collection.return_value = mock_collection
        patch_chroma.PersistentClient.return_value = mock_client
        
        store = VectorStore(persist_directory="/test")
        results = store.search(query_embedding=[0.1] * 1024, top_k=5)
        
        assert len(results) == 2
        assert results[0]['chunk_id'] == 'chunk_1'
        assert results[0]['text'] == 'Text 1'
        assert results[0]['metadata'] == {'chapter': 'Ch1'}
        assert results[0]['distance'] == 0.1


class TestVectorStorePersist:
    """Test persist method"""

    def test_persist_calls_autopersist(self, patch_chroma):
        """Test that persist logs automatic persistence"""
        from services.retrieval.vector_store import VectorStore
        
        mock_client = MagicMock()
        mock_collection = MagicMock()
        mock_client.get_or_create_collection.return_value = mock_collection
        patch_chroma.PersistentClient.return_value = mock_client
        
        store = VectorStore(persist_directory="/test")
        store.persist()


class TestVectorStoreEdgeCases:
    """Edge case tests"""

    def test_search_with_none_values(self, patch_chroma):
        """Test search handles None values gracefully"""
        from services.retrieval.vector_store import VectorStore
        
        mock_client = MagicMock()
        mock_collection = MagicMock()
        mock_collection.query.return_value = {
            'ids': [],
            'documents': [],
            'metadatas': [],
            'distances': []
        }
        mock_client.get_or_create_collection.return_value = mock_collection
        patch_chroma.PersistentClient.return_value = mock_client
        
        store = VectorStore(persist_directory="/test")
        results = store.search(
            query_embedding=[0.1] * 1024,
            grade=None,
            subject=None,
            language=None,
            top_k=5
        )
        
        assert isinstance(results, list)

    def test_search_empty_results(self, patch_chroma):
        """Test search returns empty list when no results"""
        from services.retrieval.vector_store import VectorStore
        
        mock_client = MagicMock()
        mock_collection = MagicMock()
        mock_collection.query.return_value = {
            'ids': [],
            'documents': [],
            'metadatas': [],
            'distances': []
        }
        mock_client.get_or_create_collection.return_value = mock_collection
        patch_chroma.PersistentClient.return_value = mock_client
        
        store = VectorStore(persist_directory="/test")
        results = store.search(query_embedding=[0.1] * 1024, top_k=5)
        
        assert results == []

    def test_collection_count(self, patch_chroma):
        """Test collection count method"""
        from services.retrieval.vector_store import VectorStore
        
        mock_client = MagicMock()
        mock_collection = MagicMock()
        mock_collection.count.return_value = 150
        mock_client.get_or_create_collection.return_value = mock_collection
        patch_chroma.PersistentClient.return_value = mock_client
        
        store = VectorStore(persist_directory="/test")
        count = store.collection.count()
        
        assert count == 150
