"""
Integration tests for complete RAG workflow.
"""

import pytest
import tempfile
import os
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient

from app.main import app
from app.database import get_db
from app.models.database import User, Document, Conversation, Message


class TestRAGWorkflow:
    """Integration tests for complete RAG workflow."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.client = TestClient(app)
        self.test_user_id = "test-user-123"
        self.test_document_id = "test-doc-123"
        self.test_conversation_id = "test-conv-123"
    
    @patch('app.services.rag_service.RAGService')
    @patch('app.workers.document_processing.process_document_task')
    def test_complete_document_upload_workflow(self, mock_process_task, mock_rag_service):
        """Test complete document upload workflow."""
        # Mock background task
        mock_process_task.delay.return_value = MagicMock(id="task-123")
        
        # Create test file
        with tempfile.NamedTemporaryFile(suffix='.txt', delete=False) as tmp_file:
            tmp_file.write(b"Test document content for RAG processing.")
            file_path = tmp_file.name
        
        try:
            # Mock authentication
            with patch('app.core.dependencies.get_current_active_user') as mock_auth:
                mock_user = MagicMock()
                mock_user.id = self.test_user_id
                mock_auth.return_value = mock_user
                
                # Upload document
                with open(file_path, 'rb') as f:
                    response = self.client.post(
                        "/api/v1/documents/upload",
                        files={"file": ("test.txt", f, "text/plain")},
                        data={"title": "Test Document", "description": "Test upload"}
                    )
                
                assert response.status_code == 200
                data = response.json()
                assert "id" in data
                assert data["file_name"] == "test.txt"
                assert data["status"] == "processing"
                
                # Verify background task was triggered
                mock_process_task.delay.assert_called_once()
                
        finally:
            os.unlink(file_path)
    
    @patch('app.services.rag_service.RAGService')
    def test_complete_chat_workflow(self, mock_rag_service):
        """Test complete chat workflow."""
        # Mock RAG service
        mock_rag_instance = mock_rag_service.return_value
        mock_rag_instance.query_with_rag.return_value = {
            'response': 'This is a test response based on your documents.',
            'sources': [
                {
                    'document_id': self.test_document_id,
                    'chunk_id': 'chunk_1',
                    'content': 'Relevant content from document',
                    'score': 0.95
                }
            ],
            'metadata': {
                'model': 'gpt-3.5-turbo',
                'context_chunks': 1,
                'generated_at': '2024-01-01T00:00:00Z'
            }
        }
        
        # Mock authentication
        with patch('app.core.dependencies.get_current_active_user') as mock_auth:
            mock_user = MagicMock()
            mock_user.id = self.test_user_id
            mock_auth.return_value = mock_user
            
            # Create conversation
            response = self.client.post(
                "/api/v1/conversations",
                json={
                    "title": "Test Conversation",
                    "agent_id": self.test_user_id,
                    "conversation_context": {}
                }
            )
            
            assert response.status_code == 200
            conversation_data = response.json()
            conversation_id = conversation_data["id"]
            
            # Send message
            response = self.client.post(
                f"/api/v1/conversations/{conversation_id}/chat",
                json={
                    "message": "What is this document about?",
                    "context": {}
                }
            )
            
            assert response.status_code == 200
            chat_data = response.json()
            assert "response_id" in chat_data
            assert "content" in chat_data
            assert "sources" in chat_data
            assert "metadata" in chat_data
            
            # Verify RAG service was called
            mock_rag_instance.query_with_rag.assert_called_once()
    
    @patch('app.services.rag_service.RAGService')
    def test_semantic_search_workflow(self, mock_rag_service):
        """Test semantic search workflow."""
        # Mock RAG service
        mock_rag_instance = mock_rag_service.return_value
        mock_rag_instance.search_documents.return_value = [
            {
                'chunk_id': 'chunk_1',
                'content': 'Search result content 1',
                'score': 0.95,
                'document_id': self.test_document_id,
                'chunk_index': 0,
                'metadata': {'page': 1}
            },
            {
                'chunk_id': 'chunk_2',
                'content': 'Search result content 2',
                'score': 0.87,
                'document_id': self.test_document_id,
                'chunk_index': 1,
                'metadata': {'page': 2}
            }
        ]
        
        # Mock authentication
        with patch('app.core.dependencies.get_current_active_user') as mock_auth:
            mock_user = MagicMock()
            mock_user.id = self.test_user_id
            mock_auth.return_value = mock_user
            
            # Perform search
            response = self.client.post(
                "/api/v1/search/semantic",
                json={
                    "query": "test search query",
                    "top_k": 5
                }
            )
            
            assert response.status_code == 200
            search_data = response.json()
            assert "results" in search_data
            assert len(search_data["results"]) == 2
            assert search_data["results"][0]["score"] == 0.95
            assert search_data["results"][1]["score"] == 0.87
            
            # Verify RAG service was called
            mock_rag_instance.search_documents.assert_called_once()
    
    @patch('app.services.rag_service.RAGService')
    def test_feedback_workflow(self, mock_rag_service):
        """Test feedback collection workflow."""
        # Mock authentication
        with patch('app.core.dependencies.get_current_active_user') as mock_auth:
            mock_user = MagicMock()
            mock_user.id = self.test_user_id
            mock_auth.return_value = mock_user
            
            # Submit feedback
            response = self.client.post(
                "/api/v1/feedback",
                json={
                    "conversation_id": self.test_conversation_id,
                    "response_id": "test-response-123",
                    "rating": "HELPFUL",
                    "query": "Test query",
                    "comments": "This was very helpful!"
                }
            )
            
            assert response.status_code == 200
            feedback_data = response.json()
            assert "id" in feedback_data
            assert feedback_data["rating"] == "HELPFUL"
            assert feedback_data["query"] == "Test query"
    
    def test_authentication_workflow(self):
        """Test complete authentication workflow."""
        # Register user
        response = self.client.post(
            "/api/v1/auth/register",
            json={
                "email": "test@example.com",
                "password": "testpassword123",
                "name": "Test User"
            }
        )
        
        assert response.status_code == 200
        user_data = response.json()
        assert "id" in user_data
        assert user_data["email"] == "test@example.com"
        
        # Login user
        response = self.client.post(
            "/api/v1/auth/login",
            json={
                "email": "test@example.com",
                "password": "testpassword123"
            }
        )
        
        assert response.status_code == 200
        login_data = response.json()
        assert "access_token" in login_data
        assert "user_id" in login_data
        assert login_data["email"] == "test@example.com"
        
        # Get current user
        headers = {"Authorization": f"Bearer {login_data['access_token']}"}
        response = self.client.get("/api/v1/auth/me", headers=headers)
        
        assert response.status_code == 200
        user_data = response.json()
        assert user_data["email"] == "test@example.com"
    
    @patch('app.services.rag_service.RAGService')
    def test_error_handling_workflow(self, mock_rag_service):
        """Test error handling in complete workflow."""
        # Mock RAG service to raise exception
        mock_rag_instance = mock_rag_service.return_value
        mock_rag_instance.query_with_rag.side_effect = Exception("RAG service error")
        
        # Mock authentication
        with patch('app.core.dependencies.get_current_active_user') as mock_auth:
            mock_user = MagicMock()
            mock_user.id = self.test_user_id
            mock_auth.return_value = mock_user
            
            # Create conversation
            response = self.client.post(
                "/api/v1/conversations",
                json={
                    "title": "Test Conversation",
                    "agent_id": self.test_user_id,
                    "conversation_context": {}
                }
            )
            
            conversation_id = response.json()["id"]
            
            # Send message that will cause error
            response = self.client.post(
                f"/api/v1/conversations/{conversation_id}/chat",
                json={
                    "message": "Test message",
                    "context": {}
                }
            )
            
            # Should still return 200 but with error handling
            assert response.status_code == 200
            chat_data = response.json()
            assert "response_id" in chat_data
            assert "content" in chat_data
    
    def test_health_check_workflow(self):
        """Test system health check workflow."""
        response = self.client.get("/health")
        
        assert response.status_code == 200
        health_data = response.json()
        assert "status" in health_data
        assert "timestamp" in health_data
        assert "version" in health_data
    
    @patch('app.services.rag_service.RAGService')
    def test_document_management_workflow(self, mock_rag_service):
        """Test complete document management workflow."""
        # Mock RAG service
        mock_rag_instance = mock_rag_service.return_value
        mock_rag_instance.delete_document.return_value = True
        
        # Mock authentication
        with patch('app.core.dependencies.get_current_active_user') as mock_auth:
            mock_user = MagicMock()
            mock_user.id = self.test_user_id
            mock_auth.return_value = mock_user
            
            # List documents
            response = self.client.get("/api/v1/documents/")
            assert response.status_code == 200
            documents_data = response.json()
            assert "documents" in documents_data
            
            # Get document status
            response = self.client.get(f"/api/v1/documents/{self.test_document_id}/status")
            assert response.status_code == 200
            status_data = response.json()
            assert "status" in status_data
            
            # Delete document
            response = self.client.delete(f"/api/v1/documents/{self.test_document_id}")
            assert response.status_code == 200
            delete_data = response.json()
            assert "message" in delete_data
