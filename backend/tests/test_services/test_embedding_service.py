"""
Tests for embedding service.
"""

import pytest
import numpy as np
from unittest.mock import patch, MagicMock

from app.services.embedding_service import EmbeddingService
from app.core.exceptions import EmbeddingGenerationError


class TestEmbeddingService:
    """Test cases for EmbeddingService."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.service = EmbeddingService(model_name="sentence-transformers/all-MiniLM-L6-v2")
    
    @patch('app.services.embedding_service.SentenceTransformer')
    def test_init_sentence_transformers(self, mock_transformer):
        """Test initialization with sentence-transformers model."""
        mock_model = MagicMock()
        mock_model.get_sentence_embedding_dimension.return_value = 384
        mock_transformer.return_value = mock_model
        
        service = EmbeddingService(model_name="sentence-transformers/test-model")
        
        assert service.model_name == "sentence-transformers/test-model"
        assert service.embedding_dim == 384
        mock_transformer.assert_called_once_with("sentence-transformers/test-model")
    
    @patch('app.config.settings')
    def test_init_openai(self, mock_settings):
        """Test initialization with OpenAI model."""
        mock_settings.openai_api_key = "test-key"
        
        service = EmbeddingService(model_name="text-embedding-ada-002")
        
        assert service.model_name == "text-embedding-ada-002"
        assert service.embedding_dim == 1536
    
    @patch('app.services.embedding_service.SentenceTransformer')
    def test_generate_embedding_sentence_transformers(self, mock_transformer):
        """Test embedding generation with sentence-transformers."""
        mock_model = MagicMock()
        mock_model.encode.return_value = np.array([0.1, 0.2, 0.3, 0.4])
        mock_transformer.return_value = mock_model
        
        service = EmbeddingService(model_name="sentence-transformers/test-model")
        result = service.generate_embedding("test text")
        
        assert result == [0.1, 0.2, 0.3, 0.4]
        mock_model.encode.assert_called_once_with("test text", convert_to_tensor=False)
    
    @patch('app.services.embedding_service.openai.embeddings.create')
    def test_generate_embedding_openai(self, mock_openai):
        """Test embedding generation with OpenAI."""
        mock_response = MagicMock()
        mock_response.data = [MagicMock(embedding=[0.1, 0.2, 0.3, 0.4])]
        mock_openai.return_value = mock_response
        
        service = EmbeddingService(model_name="text-embedding-ada-002")
        result = service.generate_embedding("test text")
        
        assert result == [0.1, 0.2, 0.3, 0.4]
        mock_openai.assert_called_once_with(
            model="text-embedding-ada-002",
            input="test text"
        )
    
    @patch('app.services.embedding_service.SentenceTransformer')
    def test_generate_embeddings_batch_sentence_transformers(self, mock_transformer):
        """Test batch embedding generation with sentence-transformers."""
        mock_model = MagicMock()
        mock_model.encode.return_value = np.array([[0.1, 0.2], [0.3, 0.4]])
        mock_transformer.return_value = mock_model
        
        service = EmbeddingService(model_name="sentence-transformers/test-model")
        result = service.generate_embeddings_batch(["text1", "text2"])
        
        assert result == [[0.1, 0.2], [0.3, 0.4]]
        mock_model.encode.assert_called_once_with(["text1", "text2"], convert_to_tensor=False)
    
    @patch('app.services.embedding_service.openai.embeddings.create')
    def test_generate_embeddings_batch_openai(self, mock_openai):
        """Test batch embedding generation with OpenAI."""
        mock_response = MagicMock()
        mock_response.data = [
            MagicMock(embedding=[0.1, 0.2]),
            MagicMock(embedding=[0.3, 0.4])
        ]
        mock_openai.return_value = mock_response
        
        service = EmbeddingService(model_name="text-embedding-ada-002")
        result = service.generate_embeddings_batch(["text1", "text2"])
        
        assert result == [[0.1, 0.2], [0.3, 0.4]]
        mock_openai.assert_called_once_with(
            model="text-embedding-ada-002",
            input=["text1", "text2"]
        )
    
    def test_compute_similarity(self):
        """Test cosine similarity computation."""
        embedding1 = [1.0, 0.0, 0.0]
        embedding2 = [0.0, 1.0, 0.0]
        embedding3 = [1.0, 0.0, 0.0]  # Same as embedding1
        
        # Orthogonal vectors should have similarity 0
        similarity = self.service.compute_similarity(embedding1, embedding2)
        assert abs(similarity) < 0.001
        
        # Identical vectors should have similarity 1
        similarity = self.service.compute_similarity(embedding1, embedding3)
        assert abs(similarity - 1.0) < 0.001
    
    def test_compute_similarity_zero_vectors(self):
        """Test similarity computation with zero vectors."""
        embedding1 = [0.0, 0.0, 0.0]
        embedding2 = [1.0, 0.0, 0.0]
        
        similarity = self.service.compute_similarity(embedding1, embedding2)
        assert similarity == 0.0
    
    def test_find_most_similar(self):
        """Test finding most similar embeddings."""
        query_embedding = [1.0, 0.0, 0.0]
        candidate_embeddings = [
            [0.9, 0.1, 0.0],  # High similarity
            [0.1, 0.9, 0.0],  # Low similarity
            [0.8, 0.2, 0.0],  # Medium similarity
        ]
        
        results = self.service.find_most_similar(query_embedding, candidate_embeddings, top_k=2)
        
        assert len(results) == 2
        assert results[0]['similarity'] > results[1]['similarity']
        assert results[0]['index'] == 0  # First candidate should be most similar
        assert results[1]['index'] == 2  # Third candidate should be second most similar
    
    def test_find_most_similar_empty_candidates(self):
        """Test finding similar embeddings with empty candidate list."""
        query_embedding = [1.0, 0.0, 0.0]
        candidate_embeddings = []
        
        results = self.service.find_most_similar(query_embedding, candidate_embeddings)
        
        assert results == []
    
    def test_get_embedding_dimension(self):
        """Test getting embedding dimension."""
        dimension = self.service.get_embedding_dimension()
        assert isinstance(dimension, int)
        assert dimension > 0
    
    @patch('app.services.embedding_service.SentenceTransformer')
    def test_generate_embedding_error_handling(self, mock_transformer):
        """Test error handling in embedding generation."""
        mock_model = MagicMock()
        mock_model.encode.side_effect = Exception("Model error")
        mock_transformer.return_value = mock_model
        
        service = EmbeddingService(model_name="sentence-transformers/test-model")
        
        with pytest.raises(Exception):
            service.generate_embedding("test text")
    
    @patch('app.services.embedding_service.openai.embeddings.create')
    def test_generate_embedding_openai_error_handling(self, mock_openai):
        """Test error handling in OpenAI embedding generation."""
        mock_openai.side_effect = Exception("OpenAI API error")
        
        service = EmbeddingService(model_name="text-embedding-ada-002")
        
        with pytest.raises(Exception):
            service.generate_embedding("test text")










