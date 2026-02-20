"""
Tests for vector store service.
"""

import pytest
from unittest.mock import patch, MagicMock
from qdrant_client.http.exceptions import UnexpectedResponse

from app.services.vector_store import VectorStoreService
from app.core.exceptions import VectorStoreError


class TestVectorStoreService:
    """Test cases for VectorStoreService."""
    
    def setup_method(self):
        """Set up test fixtures."""
        with patch('app.services.vector_store.QdrantClient'):
            self.service = VectorStoreService()
    
    @patch('app.services.vector_store.QdrantClient')
    def test_init(self, mock_client):
        """Test VectorStoreService initialization."""
        service = VectorStoreService()
        
        assert service.client is not None
        assert service.collection_name == "helpdeskpro_documents"
        assert service.embedding_dim == 384
    
    @patch('app.services.vector_store.QdrantClient')
    def test_create_collection_success(self, mock_client):
        """Test successful collection creation."""
        mock_client_instance = MagicMock()
        mock_client.return_value = mock_client_instance
        mock_client_instance.get_collections.return_value = MagicMock(collections=[])
        
        service = VectorStoreService()
        result = service.create_collection(embedding_dim=512)
        
        assert result is True
        assert service.embedding_dim == 512
        mock_client_instance.create_collection.assert_called_once()
    
    @patch('app.services.vector_store.QdrantClient')
    def test_create_collection_already_exists(self, mock_client):
        """Test collection creation when collection already exists."""
        mock_client_instance = MagicMock()
        mock_client.return_value = mock_client_instance
        
        # Mock existing collection
        existing_collection = MagicMock()
        existing_collection.name = "helpdeskpro_documents"
        mock_client_instance.get_collections.return_value = MagicMock(collections=[existing_collection])
        
        service = VectorStoreService()
        result = service.create_collection(embedding_dim=512)
        
        assert result is True
        mock_client_instance.create_collection.assert_not_called()
    
    @patch('app.services.vector_store.QdrantClient')
    def test_create_collection_error(self, mock_client):
        """Test collection creation error handling."""
        mock_client_instance = MagicMock()
        mock_client.return_value = mock_client_instance
        mock_client_instance.get_collections.side_effect = Exception("Connection error")
        
        service = VectorStoreService()
        
        with pytest.raises(VectorStoreError):
            service.create_collection(embedding_dim=512)
    
    @patch('app.services.vector_store.QdrantClient')
    def test_add_document_chunks(self, mock_client):
        """Test adding document chunks to vector store."""
        mock_client_instance = MagicMock()
        mock_client.return_value = mock_client_instance
        
        service = VectorStoreService()
        
        chunks = [
            {
                'id': 'chunk_1',
                'content': 'Test content 1',
                'embedding': [0.1, 0.2, 0.3],
                'metadata': {'page': 1}
            },
            {
                'id': 'chunk_2',
                'content': 'Test content 2',
                'embedding': [0.4, 0.5, 0.6],
                'metadata': {'page': 2}
            }
        ]
        
        result = service.add_document_chunks("doc-123", chunks)
        
        assert result is True
        mock_client_instance.upsert.assert_called_once()
        
        # Check that points were created correctly
        call_args = mock_client_instance.upsert.call_args
        assert call_args[1]['collection_name'] == "helpdeskpro_documents"
        points = call_args[1]['points']
        assert len(points) == 2
    
    @patch('app.services.vector_store.QdrantClient')
    def test_add_document_chunks_error(self, mock_client):
        """Test error handling in add_document_chunks."""
        mock_client_instance = MagicMock()
        mock_client.return_value = mock_client_instance
        mock_client_instance.upsert.side_effect = Exception("Upsert error")
        
        service = VectorStoreService()
        
        chunks = [{'id': 'chunk_1', 'content': 'test', 'embedding': [0.1, 0.2]}]
        
        with pytest.raises(VectorStoreError):
            service.add_document_chunks("doc-123", chunks)
    
    @patch('app.services.vector_store.QdrantClient')
    def test_search_similar(self, mock_client):
        """Test semantic search functionality."""
        mock_client_instance = MagicMock()
        mock_client.return_value = mock_client_instance
        
        # Mock search results
        mock_result1 = MagicMock()
        mock_result1.id = "point_1"
        mock_result1.score = 0.95
        mock_result1.payload = {
            'document_id': 'doc-123',
            'chunk_id': 'chunk_1',
            'content': 'Test content 1',
            'metadata': {'page': 1},
            'chunk_index': 0
        }
        
        mock_result2 = MagicMock()
        mock_result2.id = "point_2"
        mock_result2.score = 0.87
        mock_result2.payload = {
            'document_id': 'doc-123',
            'chunk_id': 'chunk_2',
            'content': 'Test content 2',
            'metadata': {'page': 2},
            'chunk_index': 1
        }
        
        mock_client_instance.search.return_value = [mock_result1, mock_result2]
        
        service = VectorStoreService()
        results = service.search_similar([0.1, 0.2, 0.3], top_k=5, score_threshold=0.8)
        
        assert len(results) == 2
        assert results[0]['score'] == 0.95
        assert results[0]['document_id'] == 'doc-123'
        assert results[0]['content'] == 'Test content 1'
        assert results[1]['score'] == 0.87
        assert results[1]['content'] == 'Test content 2'
        
        mock_client_instance.search.assert_called_once()
    
    @patch('app.services.vector_store.QdrantClient')
    def test_search_similar_with_filter(self, mock_client):
        """Test semantic search with document filter."""
        mock_client_instance = MagicMock()
        mock_client.return_value = mock_client_instance
        mock_client_instance.search.return_value = []
        
        service = VectorStoreService()
        results = service.search_similar(
            [0.1, 0.2, 0.3], 
            top_k=5, 
            document_filter="doc-123"
        )
        
        assert results == []
        mock_client_instance.search.assert_called_once()
        
        # Check that filter was applied
        call_args = mock_client_instance.search.call_args
        assert call_args[1]['query_filter'] is not None
    
    @patch('app.services.vector_store.QdrantClient')
    def test_search_similar_error(self, mock_client):
        """Test error handling in search_similar."""
        mock_client_instance = MagicMock()
        mock_client.return_value = mock_client_instance
        mock_client_instance.search.side_effect = Exception("Search error")
        
        service = VectorStoreService()
        
        with pytest.raises(VectorStoreError):
            service.search_similar([0.1, 0.2, 0.3])
    
    @patch('app.services.vector_store.QdrantClient')
    def test_delete_document(self, mock_client):
        """Test document deletion."""
        mock_client_instance = MagicMock()
        mock_client.return_value = mock_client_instance
        
        service = VectorStoreService()
        result = service.delete_document("doc-123")
        
        assert result is True
        mock_client_instance.delete.assert_called_once()
        
        # Check that filter was applied
        call_args = mock_client_instance.delete.call_args
        assert call_args[1]['collection_name'] == "helpdeskpro_documents"
        assert call_args[1]['points_selector'] is not None
    
    @patch('app.services.vector_store.QdrantClient')
    def test_delete_document_error(self, mock_client):
        """Test error handling in delete_document."""
        mock_client_instance = MagicMock()
        mock_client.return_value = mock_client_instance
        mock_client_instance.delete.side_effect = Exception("Delete error")
        
        service = VectorStoreService()
        
        with pytest.raises(VectorStoreError):
            service.delete_document("doc-123")
    
    @patch('app.services.vector_store.QdrantClient')
    def test_get_collection_info(self, mock_client):
        """Test getting collection information."""
        mock_client_instance = MagicMock()
        mock_client.return_value = mock_client_instance
        
        # Mock collection info
        mock_collection_info = MagicMock()
        mock_collection_info.config.params.vectors.size = 384
        mock_collection_info.vectors_count = 100
        mock_collection_info.indexed_vectors_count = 100
        mock_collection_info.points_count = 100
        mock_collection_info.segments_count = 1
        mock_collection_info.status = "green"
        
        mock_client_instance.get_collection.return_value = mock_collection_info
        
        service = VectorStoreService()
        info = service.get_collection_info()
        
        assert info['name'] == 384
        assert info['vectors_count'] == 100
        assert info['points_count'] == 100
        assert info['status'] == "green"
    
    @patch('app.services.vector_store.QdrantClient')
    def test_get_collection_info_error(self, mock_client):
        """Test error handling in get_collection_info."""
        mock_client_instance = MagicMock()
        mock_client.return_value = mock_client_instance
        mock_client_instance.get_collection.side_effect = Exception("Info error")
        
        service = VectorStoreService()
        info = service.get_collection_info()
        
        assert info == {}
    
    @patch('app.services.vector_store.QdrantClient')
    def test_health_check_success(self, mock_client):
        """Test successful health check."""
        mock_client_instance = MagicMock()
        mock_client.return_value = mock_client_instance
        mock_client_instance.get_collections.return_value = MagicMock(collections=[])
        
        service = VectorStoreService()
        result = service.health_check()
        
        assert result is True
    
    @patch('app.services.vector_store.QdrantClient')
    def test_health_check_failure(self, mock_client):
        """Test failed health check."""
        mock_client_instance = MagicMock()
        mock_client.return_value = mock_client_instance
        mock_client_instance.get_collections.side_effect = Exception("Health check failed")
        
        service = VectorStoreService()
        result = service.health_check()
        
        assert result is False










