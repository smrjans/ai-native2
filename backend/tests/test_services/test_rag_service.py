"""
Tests for RAG service.
"""

import pytest
from unittest.mock import patch, MagicMock
from datetime import datetime

from app.services.rag_service import RAGService
from app.core.exceptions import RAGServiceError


class TestRAGService:
    """Test cases for RAGService."""
    
    def setup_method(self):
        """Set up test fixtures."""
        with patch('app.services.rag_service.EmbeddingService'), \
             patch('app.services.rag_service.VectorStoreService'):
            self.service = RAGService()
    
    @patch('app.services.rag_service.EmbeddingService')
    @patch('app.services.rag_service.VectorStoreService')
    def test_init(self, mock_vector_store, mock_embedding_service):
        """Test RAGService initialization."""
        mock_embedding_service.return_value.get_embedding_dimension.return_value = 384
        mock_vector_store.return_value.create_collection.return_value = True
        
        service = RAGService()
        
        assert service.embedding_service is not None
        assert service.vector_store is not None
        assert service.llm_model == "gpt-3.5-turbo"
    
    @patch('app.services.rag_service.EmbeddingService')
    @patch('app.services.rag_service.VectorStoreService')
    def test_process_document(self, mock_vector_store, mock_embedding_service):
        """Test document processing."""
        # Mock embedding service
        mock_embedding = mock_embedding_service.return_value
        mock_embedding.generate_embeddings_batch.return_value = [
            [0.1, 0.2, 0.3],
            [0.4, 0.5, 0.6]
        ]
        
        # Mock vector store
        mock_vector = mock_vector_store.return_value
        mock_vector.add_document_chunks.return_value = True
        
        service = RAGService()
        
        chunks = [
            {'id': 'chunk_1', 'content': 'Test content 1', 'metadata': {}},
            {'id': 'chunk_2', 'content': 'Test content 2', 'metadata': {}}
        ]
        
        result = service.process_document("doc-123", "Test document content", chunks)
        
        assert result is True
        mock_embedding.generate_embeddings_batch.assert_called_once_with(['Test content 1', 'Test content 2'])
        mock_vector.add_document_chunks.assert_called_once()
    
    @patch('app.services.rag_service.EmbeddingService')
    @patch('app.services.rag_service.VectorStoreService')
    def test_search_documents(self, mock_vector_store, mock_embedding_service):
        """Test document search."""
        # Mock embedding service
        mock_embedding = mock_embedding_service.return_value
        mock_embedding.generate_embedding.return_value = [0.1, 0.2, 0.3]
        
        # Mock vector store
        mock_vector = mock_vector_store.return_value
        mock_vector.search_similar.return_value = [
            {
                'chunk_id': 'chunk_1',
                'content': 'Test content 1',
                'score': 0.95,
                'document_id': 'doc-123',
                'chunk_index': 0,
                'metadata': {'page': 1}
            }
        ]
        
        service = RAGService()
        results = service.search_documents("test query", top_k=5, score_threshold=0.8)
        
        assert len(results) == 1
        assert results[0]['chunk_id'] == 'chunk_1'
        assert results[0]['score'] == 0.95
        mock_embedding.generate_embedding.assert_called_once_with("test query")
        mock_vector.search_similar.assert_called_once()
    
    @patch('app.services.rag_service.EmbeddingService')
    @patch('app.services.rag_service.VectorStoreService')
    def test_generate_response(self, mock_vector_store, mock_embedding_service):
        """Test response generation."""
        service = RAGService()
        
        context_chunks = [
            {
                'chunk_id': 'chunk_1',
                'content': 'Test content 1',
                'score': 0.95,
                'document_id': 'doc-123'
            }
        ]
        
        conversation_history = [
            {'role': 'user', 'content': 'Previous question'},
            {'role': 'assistant', 'content': 'Previous answer'}
        ]
        
        with patch.object(service, '_call_llm', return_value="Generated response"):
            result = service.generate_response("test query", context_chunks, conversation_history)
            
            assert result['response'] == "Generated response"
            assert len(result['sources']) == 1
            assert result['sources'][0]['document_id'] == 'doc-123'
            assert result['metadata']['context_chunks'] == 1
    
    @patch('app.services.rag_service.EmbeddingService')
    @patch('app.services.rag_service.VectorStoreService')
    def test_query_with_rag_no_context(self, mock_vector_store, mock_embedding_service):
        """Test RAG query with no context found."""
        # Mock embedding service
        mock_embedding = mock_embedding_service.return_value
        mock_embedding.generate_embedding.return_value = [0.1, 0.2, 0.3]
        
        # Mock vector store - no results
        mock_vector = mock_vector_store.return_value
        mock_vector.search_similar.return_value = []
        
        service = RAGService()
        result = service.query_with_rag("test query")
        
        assert "couldn't find relevant information" in result['response']
        assert result['sources'] == []
        assert result['metadata']['context_chunks'] == 0
    
    @patch('app.services.rag_service.EmbeddingService')
    @patch('app.services.rag_service.VectorStoreService')
    def test_query_with_rag_with_context(self, mock_vector_store, mock_embedding_service):
        """Test RAG query with context found."""
        # Mock embedding service
        mock_embedding = mock_embedding_service.return_value
        mock_embedding.generate_embedding.return_value = [0.1, 0.2, 0.3]
        
        # Mock vector store
        mock_vector = mock_vector_store.return_value
        mock_vector.search_similar.return_value = [
            {
                'chunk_id': 'chunk_1',
                'content': 'Test content 1',
                'score': 0.95,
                'document_id': 'doc-123',
                'chunk_index': 0,
                'metadata': {'page': 1}
            }
        ]
        
        service = RAGService()
        
        with patch.object(service, '_call_llm', return_value="Generated response"):
            result = service.query_with_rag("test query")
            
            assert result['response'] == "Generated response"
            assert len(result['sources']) == 1
            assert result['metadata']['context_chunks'] == 1
    
    @patch('app.services.rag_service.EmbeddingService')
    @patch('app.services.rag_service.VectorStoreService')
    def test_delete_document(self, mock_vector_store, mock_embedding_service):
        """Test document deletion."""
        mock_vector = mock_vector_store.return_value
        mock_vector.delete_document.return_value = True
        
        service = RAGService()
        result = service.delete_document("doc-123")
        
        assert result is True
        mock_vector.delete_document.assert_called_once_with("doc-123")
    
    @patch('app.services.rag_service.EmbeddingService')
    @patch('app.services.rag_service.VectorStoreService')
    def test_health_check(self, mock_vector_store, mock_embedding_service):
        """Test health check."""
        mock_vector = mock_vector_store.return_value
        mock_vector.health_check.return_value = True
        
        service = RAGService()
        result = service.health_check()
        
        assert result['embedding_service'] is True
        assert result['vector_store'] is True
        assert result['llm_service'] is True
        assert result['overall'] is True
    
    @patch('app.services.rag_service.EmbeddingService')
    @patch('app.services.rag_service.VectorStoreService')
    def test_health_check_failure(self, mock_vector_store, mock_embedding_service):
        """Test health check failure."""
        mock_vector = mock_vector_store.return_value
        mock_vector.health_check.side_effect = Exception("Health check failed")
        
        service = RAGService()
        result = service.health_check()
        
        assert result['embedding_service'] is False
        assert result['vector_store'] is False
        assert result['llm_service'] is False
        assert result['overall'] is False
        assert 'error' in result
    
    def test_prepare_context(self):
        """Test context preparation."""
        service = RAGService()
        
        chunks = [
            {
                'chunk_id': 'chunk_1',
                'content': 'Test content 1',
                'score': 0.95
            },
            {
                'chunk_id': 'chunk_2',
                'content': 'Test content 2',
                'score': 0.87
            }
        ]
        
        context = service._prepare_context(chunks)
        
        assert "Source 1 (Score: 0.950)" in context
        assert "Test content 1" in context
        assert "Source 2 (Score: 0.870)" in context
        assert "Test content 2" in context
    
    def test_prepare_conversation_history(self):
        """Test conversation history preparation."""
        service = RAGService()
        
        history = [
            {'role': 'user', 'content': 'Question 1'},
            {'role': 'assistant', 'content': 'Answer 1'},
            {'role': 'user', 'content': 'Question 2'},
            {'role': 'assistant', 'content': 'Answer 2'},
            {'role': 'user', 'content': 'Question 3'},
            {'role': 'assistant', 'content': 'Answer 3'},
            {'role': 'user', 'content': 'Question 4'},
            {'role': 'assistant', 'content': 'Answer 4'},
            {'role': 'user', 'content': 'Question 5'},
            {'role': 'assistant', 'content': 'Answer 5'},
            {'role': 'user', 'content': 'Question 6'},  # This should be excluded (only last 5)
            {'role': 'assistant', 'content': 'Answer 6'}
        ]
        
        result = service._prepare_conversation_history(history)
        
        assert "Question 2" in result  # Should include last 5
        assert "Answer 2" in result
        assert "Question 6" not in result  # Should be excluded
        assert "Answer 6" not in result
    
    def test_prepare_conversation_history_empty(self):
        """Test conversation history preparation with empty history."""
        service = RAGService()
        
        result = service._prepare_conversation_history(None)
        assert result == ""
        
        result = service._prepare_conversation_history([])
        assert result == ""
    
    @patch('app.services.rag_service.openai.chat.completions.create')
    def test_call_llm(self, mock_openai):
        """Test LLM call."""
        mock_response = MagicMock()
        mock_response.choices = [MagicMock(message=MagicMock(content="Generated response"))]
        mock_openai.return_value = mock_response
        
        service = RAGService()
        result = service._call_llm("test query", "test context", "test history")
        
        assert result == "Generated response"
        mock_openai.assert_called_once()
        
        # Check that the system prompt includes context and history
        call_args = mock_openai.call_args
        messages = call_args[1]['messages']
        assert len(messages) == 2
        assert messages[0]['role'] == 'system'
        assert "test context" in messages[0]['content']
        assert "test history" in messages[0]['content']
        assert messages[1]['role'] == 'user'
        assert messages[1]['content'] == "test query"
    
    @patch('app.services.rag_service.openai.chat.completions.create')
    def test_call_llm_error(self, mock_openai):
        """Test LLM call error handling."""
        mock_openai.side_effect = Exception("OpenAI API error")
        
        service = RAGService()
        
        with pytest.raises(RAGServiceError):
            service._call_llm("test query", "test context", "test history")










