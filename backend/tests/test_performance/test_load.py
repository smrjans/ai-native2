"""
Performance and load tests for the RAG system.
"""

import pytest
import time
import asyncio
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch, MagicMock

from app.main import app
from fastapi.testclient import TestClient


class TestPerformance:
    """Performance tests for the RAG system."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.client = TestClient(app)
        self.test_user_id = "perf-test-user"
    
    @patch('app.core.dependencies.get_current_active_user')
    def test_concurrent_document_uploads(self, mock_auth):
        """Test concurrent document uploads."""
        mock_user = MagicMock()
        mock_user.id = self.test_user_id
        mock_auth.return_value = mock_user
        
        def upload_document(doc_id):
            """Upload a single document."""
            with patch('app.workers.document_processing.process_document_task') as mock_task:
                mock_task.delay.return_value = MagicMock(id=f"task-{doc_id}")
                
                response = self.client.post(
                    "/api/v1/documents/upload",
                    files={"file": (f"test_{doc_id}.txt", b"Test content", "text/plain")},
                    data={"title": f"Test Document {doc_id}", "description": "Performance test"}
                )
                return response.status_code
        
        # Test with 10 concurrent uploads
        start_time = time.time()
        
        with ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(upload_document, i) for i in range(10)]
            results = [future.result() for future in futures]
        
        end_time = time.time()
        total_time = end_time - start_time
        
        # All uploads should succeed
        assert all(status == 200 for status in results)
        
        # Should complete within reasonable time (5 seconds)
        assert total_time < 5.0
        
        print(f"Concurrent uploads completed in {total_time:.2f} seconds")
    
    @patch('app.core.dependencies.get_current_active_user')
    def test_concurrent_chat_requests(self, mock_auth):
        """Test concurrent chat requests."""
        mock_user = MagicMock()
        mock_user.id = self.test_user_id
        mock_auth.return_value = mock_user
        
        # Mock RAG service
        with patch('app.services.rag_service.RAGService') as mock_rag:
            mock_rag_instance = mock_rag.return_value
            mock_rag_instance.query_with_rag.return_value = {
                'response': 'Test response',
                'sources': [],
                'metadata': {}
            }
            
            def send_chat_message(conv_id):
                """Send a chat message."""
                response = self.client.post(
                    f"/api/v1/conversations/{conv_id}/chat",
                    json={
                        "message": f"Test message for conversation {conv_id}",
                        "context": {}
                    }
                )
                return response.status_code
            
            # Create conversation first
            conv_response = self.client.post(
                "/api/v1/conversations",
                json={
                    "title": "Performance Test Conversation",
                    "agent_id": self.test_user_id,
                    "conversation_context": {}
                }
            )
            conversation_id = conv_response.json()["id"]
            
            # Test with 20 concurrent chat requests
            start_time = time.time()
            
            with ThreadPoolExecutor(max_workers=20) as executor:
                futures = [executor.submit(send_chat_message, conversation_id) for _ in range(20)]
                results = [future.result() for future in futures]
            
            end_time = time.time()
            total_time = end_time - start_time
            
            # All requests should succeed
            assert all(status == 200 for status in results)
            
            # Should complete within reasonable time (10 seconds)
            assert total_time < 10.0
            
            print(f"Concurrent chat requests completed in {total_time:.2f} seconds")
    
    @patch('app.core.dependencies.get_current_active_user')
    def test_concurrent_search_requests(self, mock_auth):
        """Test concurrent search requests."""
        mock_user = MagicMock()
        mock_user.id = self.test_user_id
        mock_auth.return_value = mock_user
        
        # Mock RAG service
        with patch('app.services.rag_service.RAGService') as mock_rag:
            mock_rag_instance = mock_rag.return_value
            mock_rag_instance.search_documents.return_value = [
                {
                    'chunk_id': 'chunk_1',
                    'content': 'Search result',
                    'score': 0.95,
                    'document_id': 'doc-123',
                    'chunk_index': 0,
                    'metadata': {}
                }
            ]
            
            def perform_search(query_id):
                """Perform a search."""
                response = self.client.post(
                    "/api/v1/search/semantic",
                    json={
                        "query": f"Test search query {query_id}",
                        "top_k": 5
                    }
                )
                return response.status_code
            
            # Test with 15 concurrent search requests
            start_time = time.time()
            
            with ThreadPoolExecutor(max_workers=15) as executor:
                futures = [executor.submit(perform_search, i) for i in range(15)]
                results = [future.result() for future in futures]
            
            end_time = time.time()
            total_time = end_time - start_time
            
            # All searches should succeed
            assert all(status == 200 for status in results)
            
            # Should complete within reasonable time (8 seconds)
            assert total_time < 8.0
            
            print(f"Concurrent search requests completed in {total_time:.2f} seconds")
    
    @patch('app.core.dependencies.get_current_active_user')
    def test_memory_usage_document_processing(self, mock_auth):
        """Test memory usage during document processing."""
        import psutil
        import os
        
        mock_user = MagicMock()
        mock_user.id = self.test_user_id
        mock_auth.return_value = mock_user
        
        # Get initial memory usage
        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss / 1024 / 1024  # MB
        
        # Process multiple documents
        with patch('app.workers.document_processing.process_document_task') as mock_task:
            mock_task.delay.return_value = MagicMock(id="task-123")
            
            for i in range(5):
                response = self.client.post(
                    "/api/v1/documents/upload",
                    files={"file": (f"test_{i}.txt", b"Test content " * 1000, "text/plain")},
                    data={"title": f"Test Document {i}", "description": "Memory test"}
                )
                assert response.status_code == 200
        
        # Get final memory usage
        final_memory = process.memory_info().rss / 1024 / 1024  # MB
        memory_increase = final_memory - initial_memory
        
        # Memory increase should be reasonable (less than 100MB)
        assert memory_increase < 100
        
        print(f"Memory usage increased by {memory_increase:.2f} MB")
    
    def test_response_time_benchmarks(self):
        """Test response time benchmarks for different endpoints."""
        endpoints = [
            ("/health", "GET", None),
            ("/api/v1/auth/register", "POST", {
                "email": "benchmark@example.com",
                "password": "testpassword123",
                "name": "Benchmark User"
            }),
        ]
        
        for endpoint, method, data in endpoints:
            start_time = time.time()
            
            if method == "GET":
                response = self.client.get(endpoint)
            elif method == "POST":
                response = self.client.post(endpoint, json=data)
            
            end_time = time.time()
            response_time = end_time - start_time
            
            # Response should be successful
            assert response.status_code in [200, 201]
            
            # Response time should be reasonable (less than 2 seconds)
            assert response_time < 2.0
            
            print(f"{method} {endpoint}: {response_time:.3f} seconds")
    
    @patch('app.core.dependencies.get_current_active_user')
    def test_database_connection_pool(self, mock_auth):
        """Test database connection pool under load."""
        mock_user = MagicMock()
        mock_user.id = self.test_user_id
        mock_auth.return_value = mock_user
        
        def make_request():
            """Make a simple API request."""
            response = self.client.get("/api/v1/documents/")
            return response.status_code
        
        # Test with 50 concurrent requests
        start_time = time.time()
        
        with ThreadPoolExecutor(max_workers=50) as executor:
            futures = [executor.submit(make_request) for _ in range(50)]
            results = [future.result() for future in futures]
        
        end_time = time.time()
        total_time = end_time - start_time
        
        # All requests should succeed
        assert all(status == 200 for status in results)
        
        # Should complete within reasonable time (15 seconds)
        assert total_time < 15.0
        
        print(f"Database connection pool test completed in {total_time:.2f} seconds")
    
    def test_error_recovery_performance(self):
        """Test error recovery performance."""
        # Test with invalid endpoints
        invalid_endpoints = [
            "/api/v1/nonexistent",
            "/api/v1/documents/invalid-id",
            "/api/v1/conversations/invalid-id/chat"
        ]
        
        for endpoint in invalid_endpoints:
            start_time = time.time()
            response = self.client.get(endpoint)
            end_time = time.time()
            
            # Should return error quickly (less than 1 second)
            response_time = end_time - start_time
            assert response_time < 1.0
            
            # Should return appropriate error status
            assert response.status_code in [404, 422, 500]
            
            print(f"Error recovery for {endpoint}: {response_time:.3f} seconds")










